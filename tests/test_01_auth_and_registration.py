"""Scenarios 1 & 2: Registration (/register) and Authorization (#login-modal) on tehnomaks.ru."""
from __future__ import annotations

from pages.auth_page import AuthPage


class TestRegistrationAndAuth:
    def test_01_registration_page_loads_and_fields_present(self, driver, screenshots_dir):
        """[Позитивный] Открытие страницы регистрации /register и проверка наличия всех полей формы."""
        auth = AuthPage(driver).open_registration()
        assert "Регистрация" in auth.get_h1_text() or "Регистрация" in driver.title
        assert auth.is_visible(auth.REG_PHONE_INPUT)
        assert auth.is_visible(auth.REG_EMAIL_INPUT)
        assert auth.is_visible(auth.REG_NAME_INPUT)
        assert auth.is_visible(auth.REG_PASSWORD_INPUT)
        assert auth.is_visible(auth.REG_CONFIRM_INPUT)
        assert auth.is_visible(auth.REG_SUBMIT_BTN)
        auth.save_screenshot(screenshots_dir / "01_registration_page.png")

    def test_02_registration_negative_mismatched_passwords(self, driver, screenshots_dir):
        """[Негативный] Попытка регистрации с несовпадающими паролями отклоняется валидацией."""
        auth = AuthPage(driver).open_registration()
        auth.fill_registration_form(
            phone="9990001122",
            email="qa_negative_test_999@example.com",
            name="Тест",
            password="Password123!",
            confirm_password="DifferentPassword456!",
            accept_consent=True,
        )
        auth.submit_registration()
        assert "/register" in driver.current_url
        auth.save_screenshot(screenshots_dir / "02_registration_negative_mismatch.png")

    def test_03_registration_negative_invalid_email(self, driver):
        """[Негативный] Попытка регистрации с некорректным форматом e-mail не создает аккаунт."""
        auth = AuthPage(driver).open_registration()
        auth.fill_registration_form(
            phone="9990001122",
            email="invalid-email-format",
            name="Тест",
            password="Password123!",
            confirm_password="Password123!",
            accept_consent=True,
        )
        auth.submit_registration()
        assert "/register" in driver.current_url

    def test_04_login_modal_opens_and_switches_to_email(self, driver):
        """[Позитивный] Модальное окно авторизации открывается, содержит ссылки и переключается на вход по e-mail."""
        auth = AuthPage(driver).open_login_modal()
        assert auth.is_visible(auth.MODAL_REGISTER_LINK)
        auth.switch_to_email_login()
        assert auth.is_visible(auth.LOGIN_EMAIL_INPUT)
        assert auth.is_visible(auth.LOGIN_PASSWORD_INPUT)
        assert auth.is_visible(auth.LOGIN_SUBMIT_BTN)
        assert auth.is_visible(auth.MODAL_FORGOT_LINK)

    def test_05_login_negative_invalid_credentials(self, driver, screenshots_dir):
        """[Негативный] Вход по e-mail с несуществующими учетными данными отклоняется."""
        auth = AuthPage(driver).open_login_modal().switch_to_email_login()
        auth.login_with_email("nonexistent_qa_99999@example.com", "WrongPass!999")
        auth.save_screenshot(screenshots_dir / "03_login_negative_error.png")
        # Modal remains open or user remains unauthenticated
        assert auth.is_visible(auth.LOGIN_MODAL) or auth.is_visible(auth.HEADER_LOGIN_BTN)

    def test_06_login_negative_empty_credentials(self, driver):
        """[Негативный] Попытка входа с пустыми полями e-mail и пароля не выполняет авторизацию."""
        auth = AuthPage(driver).open_login_modal().switch_to_email_login()
        auth.login_with_email("", "")
        assert auth.is_visible(auth.LOGIN_MODAL)
