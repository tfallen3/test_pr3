"""Base Page Object encapsulating Selenium 4 explicit waits, actions, and header controls."""
from __future__ import annotations

from http import HTTPStatus
from pathlib import Path
from typing import List, Tuple
import urllib.error
import urllib.request

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Locator = Tuple[str, str]


class BasePage:
    BASE_URL = "https://tehnomaks.ru"

    HTTP_STATUS_DESCRIPTIONS: dict[int, str] = {
        200: "OK — Запрос выполнен успешно",
        301: "Moved Permanently — Ресурс перемещён навсегда",
        302: "Found — Временное перенаправление",
        400: "Bad Request — Некорректный запрос",
        401: "Unauthorized — Требуется авторизация",
        403: "Forbidden — Доступ запрещён",
        404: "Not Found — Страница не найдена",
        405: "Method Not Allowed — Метод не поддерживается",
        408: "Request Timeout — Истекло время ожидания запроса",
        410: "Gone — Ресурс удалён",
        429: "Too Many Requests — Слишком много запросов",
        500: "Internal Server Error — Внутренняя ошибка сервера",
        502: "Bad Gateway — Ошибка шлюза",
        503: "Service Unavailable — Сервис временно недоступен",
        504: "Gateway Timeout — Превышено время ожидания шлюза",
    }

    # Common header locators
    HEADER_SEARCH_INPUT: Locator = (By.ID, "search-input")
    HEADER_LOGIN_BTN: Locator = (By.CSS_SELECTOR, "a[href='#login-modal']")
    HEADER_MINICART_LINK: Locator = (By.CSS_SELECTOR, "a.header-cart-block__minicart")
    PAGE_H1: Locator = (By.TAG_NAME, "h1")

    def __init__(self, driver: WebDriver, timeout: int = 15) -> None:
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    def open(self, path: str = "/") -> "BasePage":
        url = path if path.startswith("http") else f"{self.BASE_URL}{path}"
        self.driver.get(url)
        self.wait_document_ready()
        return self

    def wait_document_ready(self) -> None:
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete")
        )

    def find_visible(self, locator: Locator, timeout: int | None = None) -> WebElement:
        w = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return w.until(EC.visibility_of_element_located(locator))

    def find_present(self, locator: Locator, timeout: int | None = None) -> WebElement:
        w = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return w.until(EC.presence_of_element_located(locator))

    def find_all(self, locator: Locator) -> List[WebElement]:
        return self.driver.find_elements(*locator)

    def is_visible(self, locator: Locator, timeout: int = 4) -> bool:
        try:
            self.find_visible(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def click(self, locator: Locator) -> None:
        el = self.find_present(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        try:
            el.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", el)

    def type_text(self, locator: Locator, text: str, clear: bool = True) -> WebElement:
        el = self.find_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        if clear:
            el.clear()
        el.send_keys(text)
        return el

    def get_h1_text(self) -> str:
        for h1 in self.driver.find_elements(*self.PAGE_H1):
            txt = (h1.text or "").strip()
            if txt:
                return txt
        return ""

    def get_body_text(self) -> str:
        return (self.driver.find_element(By.TAG_NAME, "body").text or "").strip()

    def get_http_status_code(self) -> int:
        """Returns the HTTP status code of the currently loaded page (200, 404, 500, etc.)."""
        status = self.driver.execute_script(
            "const entries = performance.getEntriesByType('navigation');"
            "return entries.length ? entries[0].responseStatus : null;"
        )
        if isinstance(status, (int, float)) and not isinstance(status, bool) and status > 0:
            return int(status)

        # Fallback if the browser does not expose PerformanceNavigationTiming.responseStatus
        user_agent = self.driver.execute_script("return navigator.userAgent;") or "Mozilla/5.0"
        req = urllib.request.Request(
            self.driver.current_url,
            headers={"User-Agent": user_agent},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return int(resp.status)
        except urllib.error.HTTPError as err:
            return int(err.code)

    @classmethod
    def describe_http_status(cls, status_code: int) -> str:
        """Returns a human-readable description for any HTTP status code."""
        if status_code in cls.HTTP_STATUS_DESCRIPTIONS:
            return cls.HTTP_STATUS_DESCRIPTIONS[status_code]
        try:
            status = HTTPStatus(status_code)
            return f"{status.phrase} — {status.description}"
        except ValueError:
            return "Неизвестный HTTP-код ответа"

    def get_http_status_info(self) -> Tuple[int, str]:
        """Returns a tuple of (status_code, description) for the currently loaded page."""
        code = self.get_http_status_code()
        return code, self.describe_http_status(code)

    def get_minicart_count(self) -> int:
        try:
            txt = (self.find_present(self.HEADER_MINICART_LINK, timeout=5).text or "").strip()
            digits = "".join(ch for ch in txt if ch.isdigit())
            return int(digits) if digits else 0
        except Exception:
            return 0

    def search_from_header(self, query: str) -> None:
        inp = self.find_visible(self.HEADER_SEARCH_INPUT)
        inp.clear()
        inp.send_keys(query)
        inp.send_keys(Keys.ENTER)

    def save_screenshot(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.driver.save_screenshot(str(p))
        return p
