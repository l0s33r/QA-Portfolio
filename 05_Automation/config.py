"""Shared automation configuration. Environment variables override public demo fixture defaults."""

import os

BASE_URL = os.getenv("SAUCE_BASE_URL", "https://www.saucedemo.com")

STANDARD_USER = os.getenv("SAUCE_STANDARD_USER", "standard_user")
LOCKED_USER = os.getenv("SAUCE_LOCKED_USER", "locked_out_user")
PROBLEM_USER = os.getenv("SAUCE_PROBLEM_USER", "problem_user")
PASSWORD = os.getenv("SAUCE_PASSWORD", "secret_sauce")

VIEWPORT = {"width": 1440, "height": 900}
