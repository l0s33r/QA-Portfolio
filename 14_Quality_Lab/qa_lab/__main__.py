"""Start the local disposable QA inventory fixture."""

import argparse
from pathlib import Path

from .service import LabServer, initialize


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path, help="New SQLite file")
    parser.add_argument("--log", required=True, type=Path, help="Request JSONL file")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    initialize(args.database)
    with LabServer(args.database, args.log, args.port) as server:
        print(server.url, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
