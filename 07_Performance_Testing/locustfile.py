"""Locust scenarios for a disposable, self-hosted Restful-Booker instance."""

from urllib.parse import urlsplit

from locust import HttpUser, between, task
from locust.exception import StopUser

BOOKING_PAYLOAD = {
    "firstname": "Ivan",
    "lastname": "Petrov",
    "totalprice": 111,
    "depositpaid": True,
    "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-10"},
    "additionalneeds": "Breakfast",
}


class BookerUser(HttpUser):
    """Typical API client: reads the list, fetches a record and creates a booking."""

    host = "http://127.0.0.1:3001"
    wait_time = between(1, 3)

    def on_start(self):
        if urlsplit(self.host).hostname not in {"localhost", "127.0.0.1", "::1"}:
            self.environment.process_exit_code = 2
            raise StopUser("Load scenarios require a private loopback target.")

    @task(3)
    def list_bookings(self):
        """Read list (weight 3, most common)."""
        with self.client.get("/booking", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Expected 200, got {response.status_code}")
            elif not isinstance(response.json(), list):
                response.failure("Response is not a list")
            else:
                response.success()

    @task(2)
    def get_booking_by_id(self):
        """Retrieve booking by identifier."""
        with self.client.get("/booking/1", catch_response=True) as response:
            if response.status_code not in (200, 404):
                response.failure(f"Unexpected status {response.status_code}")
            else:
                response.success()

    @task(1)
    def create_booking(self):
        """Create a booking and validate response structure."""
        with self.client.post(
            "/booking", json=BOOKING_PAYLOAD, catch_response=True
        ) as response:
            if response.status_code != 200:
                response.failure(f"Expected 200, got {response.status_code}")
                return
            body = response.json()
            if "bookingid" not in body or "booking" not in body:
                response.failure("Response missing 'bookingid' or 'booking'")
            else:
                response.success()

    @task(1)
    def health_check(self):
        """Health check."""
        self.client.get("/ping")
