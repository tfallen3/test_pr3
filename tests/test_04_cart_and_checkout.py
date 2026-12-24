"""Scenarios 6, 7 & 8: Add to Cart, Edit/Delete Cart, Promocode (neg), and Checkout validation."""
from __future__ import annotations

import pytest

from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage


@pytest.fixture
def cart_with_one_item(driver):
    """Ensures a clean cart with exactly 1 laptop before the test and cleans up afterward."""
    cart = CartPage(driver).open_cart()
    while cart.get_item_count() > 0:
        cart.delete_first_item()
    catalog = CatalogPage(driver).open_noutbuki()
    catalog.add_first_product_to_cart()
    yield cart
    # Cleanup any remaining items after the test
    cart.open_cart()
    while cart.get_item_count() > 0:
        cart.delete_first_item()


class TestCartAndCheckout:
    def test_13_add_product_to_cart_positive(self, driver, cart_with_one_item, screenshots_dir):
        """[Позитивный] Добавление товара из каталога в корзину обновляет счетчик и отображает товар в /basket."""
        catalog = CatalogPage(driver)
        assert catalog.get_minicart_count() >= 1

        cart = cart_with_one_item.open_cart()
        assert cart.get_item_count() == 1
        assert len(cart.get_first_item_title()) > 0
        assert cart.get_total_price_rub() > 0
        cart.save_screenshot(screenshots_dir / "08_cart_added.png")

    def test_14_edit_cart_quantity_increase_and_decrease_positive(self, cart_with_one_item, screenshots_dir):
        """[Позитивный] Увеличение (+) и уменьшение (–) количества товара в корзине пересчитывает сумму."""
        cart = cart_with_one_item.open_cart()
        price_one = cart.get_total_price_rub()
        assert cart.get_first_item_quantity() == 1

        cart.increase_first_item_quantity()
        assert cart.get_first_item_quantity() == 2
        price_two = cart.get_total_price_rub()
        assert price_two > price_one
        cart.save_screenshot(screenshots_dir / "09_cart_qty_increased.png")

        cart.decrease_first_item_quantity()
        assert cart.get_first_item_quantity() == 1

    def test_15_cart_invalid_promocode_negative(self, cart_with_one_item):
        """[Негативный] Применение несуществующего промокода не изменяет итоговую стоимость заказа."""
        cart = cart_with_one_item.open_cart()
        price_before = cart.get_total_price_rub()
        cart.apply_promocode("INVALID_QA_PROMO_99999")
        price_after = cart.get_total_price_rub()
        assert price_after == price_before

    def test_16_delete_product_from_cart_positive(self, cart_with_one_item, screenshots_dir):
        """[Позитивный] Удаление единственного товара из корзины очищает список позиций."""
        cart = cart_with_one_item.open_cart()
        assert cart.get_item_count() == 1
        cart.delete_first_item()
        assert cart.get_item_count() == 0
        cart.save_screenshot(screenshots_dir / "10_cart_after_delete.png")

    def test_17_checkout_step2_form_ready_positive(self, cart_with_one_item, screenshots_dir):
        """[Позитивный] Переход на шаг оформления заказа отображает форму контактов и позволяет ввести данные."""
        cart = cart_with_one_item.open_cart()
        cart.proceed_to_checkout_step2()
        assert cart.is_visible(cart.GUEST_NAME_INPUT)
        assert cart.is_visible(cart.GUEST_PHONE_INPUT)
        assert cart.is_visible(cart.GUEST_EMAIL_INPUT)
        assert cart.is_visible(cart.PLACE_ORDER_BTN)

        # Fill contact fields without submitting a real production order
        cart.fill_guest_checkout_fields(
            name="Иванов Александр Александрович",
            phone="9001234567",
            email="qa.student@example.com",
        )
        cart.save_screenshot(screenshots_dir / "11_checkout_step2_filled.png")

    def test_18_checkout_negative_empty_required_fields(self, driver, cart_with_one_item, screenshots_dir):
        """[Негативный] Попытка оформить заказ с пустыми обязательными полями блокируется валидацией."""
        cart = cart_with_one_item.open_cart()
        cart.proceed_to_checkout_step2()
        cart.submit_empty_or_invalid_order()
        assert "/basket" in driver.current_url
        assert cart.is_visible(cart.GUEST_NAME_INPUT)
        cart.save_screenshot(screenshots_dir / "12_checkout_negative_empty.png")
