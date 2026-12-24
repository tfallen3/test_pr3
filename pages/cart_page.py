"""Page Object for Shopping Cart and Checkout flow (/basket) on tehnomaks.ru."""
from __future__ import annotations

import re
import time

from selenium.webdriver.common.by import By

from .base_page import BasePage, Locator


class CartPage(BasePage):
    BASKET_URL = "/basket"

    # Cart item locators
    CART_ITEMS: Locator = (By.CSS_SELECTOR, ".cart-item")
    ITEM_TITLE: Locator = (By.CSS_SELECTOR, ".cart-item__title")
    ITEM_QTY_INPUT: Locator = (By.CSS_SELECTOR, ".cart-item input.cart-item__count")
    ITEM_PLUS_BTN: Locator = (By.CSS_SELECTOR, ".cart-item a[href*='add_num_basket']")
    ITEM_MINUS_BTN: Locator = (By.CSS_SELECTOR, ".cart-item a.cart-item__increment[href*='remove_num_basket']")
    ITEM_DELETE_BTN: Locator = (By.XPATH, "//div[contains(@class,'cart-item')]//a[contains(@class,'cart-item__delete') and contains(.,'удалить')]")
    ITEM_DELETE_ANY: Locator = (By.CSS_SELECTOR, ".cart-item a.cart-item__delete")
    TOTAL_COUNT_LABEL: Locator = (By.CSS_SELECTOR, ".product-count")
    SUMMARY_PRICE: Locator = (By.CSS_SELECTOR, ".cart-step-one-sum-price strong")

    # Promocode controls
    COUPON_TOGGLE_TEXT: Locator = (By.CSS_SELECTOR, ".coupon .switch-wrapper__text")
    COUPON_INPUT: Locator = (By.CSS_SELECTOR, ".coupon input.coupon__value")
    COUPON_APPLY_BTN: Locator = (By.CSS_SELECTOR, ".coupon button.coupon_apply")

    # Checkout step transition & Step 2 form
    CONTINUE_CHECKOUT_BTN: Locator = (By.XPATH, "//*[contains(text(),'Продолжить оформление')]")
    DELIVERY_PICKUP_TAB: Locator = (By.XPATH, "//*[normalize-space(text())='Самовывоз']")
    DELIVERY_COURIER_TAB: Locator = (By.XPATH, "//*[normalize-space(text())='Доставка курьером']")
    GUEST_NAME_INPUT: Locator = (By.CSS_SELECTOR, "input[name='guest_name']")
    GUEST_PHONE_INPUT: Locator = (By.CSS_SELECTOR, "input[name='guest_phone']")
    GUEST_EMAIL_INPUT: Locator = (By.CSS_SELECTOR, "input[name='guest_mail']")
    PLACE_ORDER_BTN: Locator = (By.XPATH, "//button[contains(.,'Оформить заказ')]")

    def open_cart(self) -> "CartPage":
        self.open(self.BASKET_URL)
        time.sleep(2.0)
        return self

    def get_item_count(self) -> int:
        return len(self.find_all(self.CART_ITEMS))

    def get_first_item_quantity(self) -> int:
        item = self.find_present(self.CART_ITEMS)
        dc = item.get_attribute("data-count")
        if dc and dc.isdigit():
            return int(dc)
        inp = self.find_present(self.ITEM_QTY_INPUT)
        val = (inp.get_attribute("value") or "0").strip()
        return int(val) if val.isdigit() else 0

    def get_first_item_title(self) -> str:
        return (self.find_present(self.ITEM_TITLE).text or "").strip()

    def get_total_price_rub(self) -> int:
        els = self.find_all(self.SUMMARY_PRICE)
        for el in els:
            txt = (el.text or "").strip()
            m = re.search(r"(\d[\d\s]+)\s*₽", txt)
            if m:
                return int(re.sub(r"\s+", "", m.group(1)))
        return 0

    def increase_first_item_quantity(self) -> None:
        btn = self.find_present(self.ITEM_PLUS_BTN)
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(2.0)

    def decrease_first_item_quantity(self) -> None:
        btn = self.find_present(self.ITEM_MINUS_BTN)
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(2.0)

    def delete_first_item(self) -> None:
        btns = self.find_all(self.ITEM_DELETE_BTN)
        if not btns:
            btns = self.find_all(self.ITEM_DELETE_ANY)
        assert len(btns) > 0, "Delete button not found in cart item"
        self.driver.execute_script("arguments[0].click();", btns[-1])
        time.sleep(2.5)

    def apply_promocode(self, code: str) -> None:
        if not self.is_visible(self.COUPON_INPUT, timeout=2):
            toggle = self.find_present(self.COUPON_TOGGLE_TEXT)
            self.driver.execute_script("arguments[0].click();", toggle)
            time.sleep(0.5)
        inp = self.find_visible(self.COUPON_INPUT)
        inp.clear()
        inp.send_keys(code)
        btn = self.find_present(self.COUPON_APPLY_BTN)
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(1.5)

    def proceed_to_checkout_step2(self) -> None:
        btn = self.find_present(self.CONTINUE_CHECKOUT_BTN)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        self.driver.execute_script("arguments[0].click();", btn)
        self.find_visible(self.GUEST_NAME_INPUT, timeout=10)
        if not self.is_visible(self.PLACE_ORDER_BTN, timeout=5):
            for tab in (self.DELIVERY_PICKUP_TAB, self.DELIVERY_COURIER_TAB):
                els = self.find_all(tab)
                if els:
                    self.driver.execute_script("arguments[0].click();", els[0])
                    if self.is_visible(self.PLACE_ORDER_BTN, timeout=5):
                        break
        time.sleep(0.8)

    def fill_guest_checkout_fields(self, name: str, phone: str, email: str) -> None:
        self.type_text(self.GUEST_NAME_INPUT, name)
        self.type_text(self.GUEST_PHONE_INPUT, phone)
        self.type_text(self.GUEST_EMAIL_INPUT, email)

    def submit_empty_or_invalid_order(self) -> None:
        btn = self.find_present(self.PLACE_ORDER_BTN)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        self.driver.execute_script("arguments[0].click();", btn)
        time.sleep(2.0)
