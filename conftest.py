"""Pytest fixtures for Selenium 4 UI test suite (tehnomaks.ru)."""
from __future__ import annotations

import time
from pathlib import Path
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = "https://tehnomaks.ru"
SCREENSHOTS_DIR = Path(__file__).parent / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def _browser():
    """Creates a single headless Google Chrome WebDriver instance for the test session."""
    options = Options()
    options.page_load_strategy = "eager"
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--lang=ru-RU")

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(30)
    browser.implicitly_wait(2)
    yield browser
    browser.quit()


@pytest.fixture(scope="function")
def driver(_browser):
    """Provides the WebDriver with polite pacing between tests to avoid server rate limiting."""
    yield _browser
    time.sleep(1.5)


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def screenshots_dir() -> Path:
    return SCREENSHOTS_DIR
