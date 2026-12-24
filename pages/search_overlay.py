"""Page Object for SoftIQ live Search Overlay triggered from the header search input."""
from __future__ import annotations

import time
from typing import List

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from .base_page import BasePage, Locator


class SearchOverlay(BasePage):
    MODAL_ROOT: Locator = (By.ID, "softiqModalTarget")
    RESULT_PRODUCT_LINKS: Locator = (By.CSS_SELECTOR, "#softiqModalTarget a[href*='/catalog/detail/']")
    RESULT_CARDS: Locator = (By.CSS_SELECTOR, "#softiqModalTarget [class*='card']")

    def search_query(self, query: str) -> "SearchOverlay":
        self.open("/")
        # Allow SoftIQ widget script to mount and bind to #search-input
        time.sleep(2.5)
        inp = self.find_visible(self.HEADER_SEARCH_INPUT)
        inp.click()
        inp.send_keys(Keys.CONTROL + "a")
        inp.send_keys(Keys.BACKSPACE)
        inp.send_keys(query)
        self.find_present(self.MODAL_ROOT, timeout=10)
        try:
            self.wait.until(
                lambda d: any(
                    marker in (d.find_element(*self.MODAL_ROOT).text or "").lower()
                    for marker in ("показать все результаты", "ничего не найдено")
                )
            )
        except Exception:
            pass
        time.sleep(0.5)
        return self

    def get_modal_text(self) -> str:
        return (self.find_present(self.MODAL_ROOT).text or "").strip()

    def get_result_links(self) -> List[str]:
        links = self.find_all(self.RESULT_PRODUCT_LINKS)
        return [a.get_attribute("href") or "" for a in links]

    def get_result_card_count(self) -> int:
        cards = self.find_all(self.RESULT_CARDS)
        if cards:
            return len(cards)
        return len(self.find_all(self.RESULT_PRODUCT_LINKS))
