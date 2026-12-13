"""Page Object for Authentication modal (#login-modal) and Registration page (/register)."""
from __future__ import annotations

import time
from selenium.webdriver.common.by import By

from .base_page import BasePage, Locator


class AuthPage(BasePage):
    REGISTER_URL = "/register"
    FORGOT_URL = "/forgot_pass"

    # Login modal locators
    LOGIN_MODAL: Locator = (By.ID, "login-modal")
    SWITCH_TO_EMAIL_LINK: Locator = (By.CSS_SELECTOR, "#login-modal a.auth__change-email")
    LOGIN_EMAIL_INPUT: Locator = (By.ID, "login_email")
    LOGIN_PASSWORD_INPUT: Locator = (By.ID, "login_password")
    LOGIN_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "#login-modal button.auth__btn-login")
    MODAL_REGISTER_LINK: Locator = (By.CSS_SELECTOR, "#login-modal a[href*='/register']")
    MODAL_FORGOT_LINK: Locator = (By.CSS_SELECTOR, "#login-modal a[href*='/forgot_pass']")

    # Registration form locators (/register)
    REG_PHONE_INPUT: Locator = (By.ID, "user_phone")
    REG_PASSWORD_INPUT: Locator = (By.CSS_SELECTOR, "form[action*='/register'] input[name='password']")
    REG_CONFIRM_INPUT: Locator = (By.CSS_SELECTOR, "form[action*='/register'] input[name='password_confirmation']")
    REG_EMAIL_INPUT: Locator = (By.ID, "user_email")
    REG_NAME_INPUT: Locator = (By.CSS_SELECTOR, "form[action*='/register'] input[name='name']")
    REG_CONSENT_CHECKBOX: Locator = (By.CSS_SELECTOR, "form[action*='/register'] input[type='checkbox']")
    REG_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "form[action*='/register'] button.auth__btn")

    def open_login_modal(self) -> "AuthPage":
        self.open("/")
        time.sleep(0.8)
        self.click(self.HEADER_LOGIN_BTN)
        self.find_visible(self.LOGIN_MODAL)
        return self

    def switch_to_email_login(self) -> "AuthPage":
        self.click(self.SWITCH_TO_EMAIL_LINK)
        self.find_visible(self.LOGIN_EMAIL_INPUT)
        return self

    def login_with_email(self, email: str, password: str) -> None:
        self.type_text(self.LOGIN_EMAIL_INPUT, email)
        self.type_text(self.LOGIN_PASSWORD_INPUT, password)
        self.click(self.LOGIN_SUBMIT_BTN)
        time.sleep(2.0)

    def open_registration(self) -> "AuthPage":
        self.open(self.REGISTER_URL)
        self.find_visible(self.REG_EMAIL_INPUT)
        return self

    def fill_registration_form(
        self,
        phone: str = "",
        email: str = "",
        name: str = "",
        password: str = "",
        confirm_password: str = "",
        accept_consent: bool = True,
    ) -> None:
        self.type_text(self.REG_PHONE_INPUT, phone)
        self.type_text(self.REG_EMAIL_INPUT, email)
        self.type_text(self.REG_NAME_INPUT, name)
        self.type_text(self.REG_PASSWORD_INPUT, password)
        self.type_text(self.REG_CONFIRM_INPUT, confirm_password)
        if accept_consent:
            cb = self.find_present(self.REG_CONSENT_CHECKBOX)
            if not cb.is_selected():
                self.driver.execute_script("arguments[0].click();", cb)

    def submit_registration(self) -> None:
        self.click(self.REG_SUBMIT_BTN)
        time.sleep(2.0)
