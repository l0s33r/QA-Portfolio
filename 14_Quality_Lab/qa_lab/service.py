"""Local test target, deliberately small enough to understand during QA review.

This is a fixture, not a production service. The contract is maintained
separately in contracts/api-contract.json and tested by black-box consumers.
"""

from __future__ import annotations

import json
import re
import sqlite3
import threading
import time
import uuid
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

PRODUCTS = (("HEADPHONES", "Headphones", 12999, 8), ("CABLE", "USB cable", 1599, 1))
# Synthetic, deliberately public fixture identities; no real credentials.
IDENTITIES = {"Bearer qa-alice": "alice", "Bearer qa-bob": "bob"}
MAX_BODY = 4096
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")
ORDER = re.compile(r"/api/orders/([0-9a-f]{32})(/cancel)?\Z")

SCHEMA = """
CREATE TABLE products (
    sku TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK(price_cents > 0),
    stock INTEGER NOT NULL CHECK(stock >= 0)
);
CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    sku TEXT NOT NULL REFERENCES products(sku),
    quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 5),
    price_cents INTEGER NOT NULL CHECK(price_cents > 0),
    state TEXT NOT NULL CHECK(state IN ('reserved','cancelled')),
    idempotency_key TEXT NOT NULL,
    UNIQUE(owner, idempotency_key)
);
"""


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code = status, code


@dataclass(frozen=True)
class Result:
    status: int
    payload: dict
    location: str | None = None


def initialize(db: Path) -> None:
    """Create a fresh database; never reset or overwrite an existing file."""
    with db.open("xb"):
        pass
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA)
        conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", PRODUCTS)
        conn.commit()


@contextmanager
def connection(db: Path, *, write: bool = False):
    conn = sqlite3.connect(db, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        if write:
            # Serialize read-check-write business transitions with SQLite's
            # writer lock. A concurrent client sees committed inventory.
            conn.execute("BEGIN IMMEDIATE")
        yield conn
        if write:
            conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def order_payload(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "sku": row["sku"],
        "quantity": row["quantity"],
        "unit_price_cents": row["price_cents"],
        "total_cents": row["quantity"] * row["price_cents"],
        "state": row["state"],
    }


def owned_order(conn: sqlite3.Connection, owner: str, order_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT * FROM orders WHERE id = ? AND owner = ?", (order_id, owner)
    ).fetchone()
    if row is None:
        # Do not reveal whether an identifier belongs to another user.
        raise ApiError(404, "order_not_found", "Order not found.")
    return row


def reserve(db: Path, owner: str, key: str, payload: dict) -> Result:
    sku, quantity = payload.get("sku"), payload.get("quantity")
    if (
        set(payload) != {"sku", "quantity"}
        or not isinstance(sku, str)
        or not sku
        or len(sku) > 40
        or type(quantity) is not int
        or not 1 <= quantity <= 5
    ):
        raise ApiError(
            422, "invalid_order", "Provide sku and an integer quantity from 1 to 5."
        )
    with connection(db, write=True) as conn:
        previous = conn.execute(
            "SELECT * FROM orders WHERE owner = ? AND idempotency_key = ?", (owner, key)
        ).fetchone()
        if previous is not None:
            if (previous["sku"], previous["quantity"]) != (sku, quantity):
                raise ApiError(
                    409, "idempotency_conflict", "Key was used for another order."
                )
            return Result(200, order_payload(previous))
        product = conn.execute(
            "SELECT * FROM products WHERE sku = ?", (sku,)
        ).fetchone()
        if product is None:
            raise ApiError(404, "product_not_found", "Product not found.")
        changed = conn.execute(
            "UPDATE products SET stock = stock - ? WHERE sku = ? AND stock >= ?",
            (quantity, sku, quantity),
        )
        if changed.rowcount != 1:
            raise ApiError(409, "out_of_stock", "Insufficient stock.")
        order_id = uuid.uuid4().hex
        conn.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
            (order_id, owner, sku, quantity, product["price_cents"], "reserved", key),
        )
        return Result(
            201,
            order_payload(owned_order(conn, owner, order_id)),
            f"/api/orders/{order_id}",
        )


def cancel(db: Path, owner: str, order_id: str) -> Result:
    with connection(db, write=True) as conn:
        row = owned_order(conn, owner, order_id)
        if row["state"] == "reserved":
            conn.execute(
                "UPDATE orders SET state = 'cancelled' WHERE id = ?", (order_id,)
            )
            conn.execute(
                "UPDATE products SET stock = stock + ? WHERE sku = ?",
                (row["quantity"], row["sku"]),
            )
        return Result(200, order_payload(owned_order(conn, owner, order_id)))


def reject_duplicate_pairs(pairs: list[tuple[str, object]]) -> dict:
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Duplicate JSON key")
        value[key] = item
    return value


class LabServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, db: Path, log: Path, port: int = 0):
        self.db, self.log = db, log
        self.log_lock = threading.Lock()
        super().__init__(("127.0.0.1", port), Handler)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_address[1]}"

    def record(self, event: dict) -> None:
        with self.log_lock, self.log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, separators=(",", ":")) + "\n")


class Handler(BaseHTTPRequestHandler):
    server: LabServer
    protocol_version = "HTTP/1.1"

    def log_message(self, _format, *_args):
        pass  # Structured request events below are the diagnostic source.

    def send_body(
        self,
        status: int,
        data: bytes,
        content_type: str,
        request_id: str,
        location: str | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Request-ID", request_id)
        self.send_header("Cache-Control", "no-store")
        # Closing avoids leftover request bodies poisoning the next request on a
        # socket after an early validation/authentication failure.
        self.send_header("Connection", "close")
        if location:
            self.send_header("Location", location)
        self.end_headers()
        self.wfile.write(data)
        self.close_connection = True

    def owner(self) -> str:
        owner = IDENTITIES.get(self.headers.get("Authorization", ""))
        if owner is None:
            raise ApiError(
                401, "unauthorized", "Valid fixture bearer token is required."
            )
        return owner

    def document(self) -> dict:
        if self.headers.get_content_type() != "application/json":
            raise ApiError(415, "unsupported_media_type", "Send application/json.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ApiError(400, "invalid_json", "Invalid body length.") from exc
        if length > MAX_BODY:
            raise ApiError(413, "body_too_large", "Body exceeds 4096 bytes.")
        if length <= 0:
            raise ApiError(400, "invalid_json", "Request body is required.")
        try:
            data = json.loads(
                self.rfile.read(length), object_pairs_hook=reject_duplicate_pairs
            )
        except (UnicodeDecodeError, ValueError) as exc:
            raise ApiError(
                400, "invalid_json", "Malformed or duplicate-key JSON."
            ) from exc
        if not isinstance(data, dict):
            raise ApiError(422, "invalid_order", "Provide a JSON object.")
        return data

    def route(self, path: str) -> Result:
        if path == "/api/products" and self.command == "GET":
            with connection(self.server.db) as conn:
                products = [
                    dict(row)
                    for row in conn.execute("SELECT * FROM products ORDER BY sku")
                ]
            return Result(200, {"products": products})
        if path == "/api/orders" and self.command == "POST":
            owner = self.owner()
            key = self.headers.get("Idempotency-Key", "")
            if not KEY.fullmatch(key):
                raise ApiError(
                    422, "invalid_key", "A valid Idempotency-Key is required."
                )
            return reserve(self.server.db, owner, key, self.document())
        match = ORDER.fullmatch(path)
        if match:
            order_id, cancellation = match.groups()
            if cancellation and self.command == "POST":
                return cancel(self.server.db, self.owner(), order_id)
            if not cancellation and self.command == "GET":
                with connection(self.server.db) as conn:
                    return Result(
                        200, order_payload(owned_order(conn, self.owner(), order_id))
                    )
        raise ApiError(404, "not_found", "Route not found.")

    def dispatch(self) -> None:
        request_id, started = uuid.uuid4().hex, time.monotonic()
        path = urlsplit(self.path).path
        error_code = None
        location = None
        content_type = "application/json; charset=utf-8"
        try:
            if path == "/" and self.command == "GET":
                status = 200
                data = Path(__file__).with_name("index.html").read_bytes()
                content_type = "text/html; charset=utf-8"
            else:
                result = self.route(path)
                status, location = result.status, result.location
                data = json.dumps(result.payload).encode("utf-8")
        except ApiError as exc:
            status, error_code = exc.status, exc.code
            data = json.dumps(
                {"error": exc.code, "message": str(exc), "request_id": request_id}
            ).encode()
        except sqlite3.Error:
            status, error_code = 503, "database_error"
            data = json.dumps(
                {
                    "error": error_code,
                    "message": "Database operation failed.",
                    "request_id": request_id,
                }
            ).encode()
        self.server.record(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "request_id": request_id,
                "method": self.command,
                "path": path,
                "status": status,
                "duration_ms": round((time.monotonic() - started) * 1000, 2),
                "error": error_code,
            }
        )
        self.send_body(status, data, content_type, request_id, location)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = dispatch
