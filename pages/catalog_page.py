"""Page Object for tehnomaks.ru Catalog section and Price/Attribute Filter."""
from __future__ import annotations

import re
import time
from typing import List

from selenium.webdriver.common.by import By

from .base_page import BasePage, Locator


class CatalogPage(BasePage):
    NOUTBUKI_URL = "/catalog/section/noutbuki"

    # Product list locators
    ADD_TO_CART_BTNS: Locator = (By.CSS_SELECTOR, "a.add_to_cart")
    PRODUCT_CARDS: Locator = (By.CSS_SELECTOR, ".product-card-list")
    PRODUCT_TITLES: Locator = (By.CSS_SELECTOR, ".product-card-list a[href*='/catalog/detail/']")

    # Sidebar Filter locators
    PRICE_MIN_INPUT: Locator = (By.ID, "price_min")
    PRICE_MAX_INPUT: Locator = (By.ID, "price_max")
    IN_STOCK_RADIO: Locator = (By.ID, "in_stock")
    FILTER_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "button.price-filter__submit")

    def open_noutbuki(self) -> "CatalogPage":
        self.open(self.NOUTBUKI_URL)
        time.sleep(1.5)
        return self

    def get_buyable_product_count(self) -> int:
        return len(self.find_all(self.ADD_TO_CART_BTNS))

    def get_product_card_count(self) -> int:
        return len(self.find_all(self.PRODUCT_CARDS))

    def get_displayed_prices(self) -> List[int]:
        prices: List[int] = []
        for card in self.find_all(self.PRODUCT_CARDS):
            txt = card.text or ""
            matches = re.findall(r"(\d[\d\s]{2,})\s*₽", txt)
            if matches:
                val = int(re.sub(r"\s+", "", matches[0]))
                prices.append(val)
        return prices

    def _expand_price_filter(self) -> None:
        el = self.find_present(self.PRICE_MIN_INPUT)
        self.driver.execute_script(
            "var d = arguments[0].closest('details'); if (d) d.open = true;",
            el,
        )
        time.sleep(0.3)

    def apply_price_filter(self, min_price: str | None = None, max_price: str | None = None) -> None:
        self._expand_price_filter()
        if min_price is not None:
            el_min = self.find_visible(self.PRICE_MIN_INPUT)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el_min)
            el_min.clear()
            el_min.send_keys(min_price)
        if max_price is not None:
            el_max = self.find_visible(self.PRICE_MAX_INPUT)
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el_max)
            el_max.clear()
            el_max.send_keys(max_price)
        time.sleep(0.5)
        btn = self.find_present(self.FILTER_SUBMIT_BTN)
        self.driver.execute_script("arguments[0].click();", btn)
        self.wait_document_ready()
        time.sleep(2.0)

    def add_first_product_to_cart(self) -> None:
        btns = self.find_all(self.ADD_TO_CART_BTNS)
        assert len(btns) > 0, "No add_to_cart buttons found in catalog"
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btns[0])
        self.driver.execute_script("arguments[0].click();", btns[0])
        time.sleep(2.5)
