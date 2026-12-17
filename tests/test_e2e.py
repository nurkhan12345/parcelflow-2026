import os
import subprocess
import sys
import time

import httpx
import pytest
from playwright.sync_api import expect, sync_playwright

URL = "http://127.0.0.1:8765"


@pytest.fixture
def page(tmp_path):
    env = {**os.environ, "PARCEL_DB": str(tmp_path / "db.json")}
    command = [sys.executable, "-m", "uvicorn", "app:app", "--port", "8765"]
    with subprocess.Popen(command, env=env) as server:
        try:
            for _ in range(50):
                try:
                    httpx.get(URL)
                    break
                except httpx.ConnectError:
                    time.sleep(0.2)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                tab = browser.new_page()
                tab.goto(URL)
                yield tab
                browser.close()
        finally:
            server.terminate()


def create_parcel(page, name, weight):
    page.fill("#name", name)
    page.fill("#weight", weight)
    page.fill("#distance", "100")
    page.click("#add")


def test_create_and_ship(page):
    create_parcel(page, "Али", "2")
    expect(page.locator("#list li")).to_contain_text("1700 ₸ [created]")
    page.get_by_role("button", name="in_transit").click()
    expect(page.locator("#list li")).to_contain_text("[in_transit]")


def test_invalid_weight_shows_error(page):
    create_parcel(page, "Али", "500")
    expect(page.locator("#msg")).to_contain_text("Вес должен быть")
    expect(page.locator("#list li")).to_have_count(0)
