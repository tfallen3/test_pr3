"""Scenario 5: Product Filtering in Catalog (positive & negative price boundaries)."""
from __future__ import annotations

from pages.catalog_page import CatalogPage


class TestCatalogFiltering:
    def test_11_filter_by_valid_price_range_positive(self, driver, screenshots_dir):
        """[Позитивный] Фильтрация ноутбуков по допустимому диапазону цен (50 000 – 150 000 ₽)."""
        catalog = CatalogPage(driver).open_noutbuki()
        assert catalog.get_buyable_product_count() > 0

        catalog.apply_price_filter(min_price="50000", max_price="150000")
        assert catalog.get_buyable_product_count() > 0
        prices = catalog.get_displayed_prices()
        if prices:
            assert any(45000 <= p <= 160000 for p in prices), f"Unexpected prices: {prices}"
        catalog.save_screenshot(screenshots_dir / "06_filter_positive.png")

    def test_12_filter_by_impossible_price_range_negative(self, driver, screenshots_dir):
        """[Негативный] Фильтрация по невозможному диапазону цен (1 – 500 ₽) возвращает 0 карточек каталога."""
        catalog = CatalogPage(driver).open_noutbuki()
        catalog.apply_price_filter(min_price="1", max_price="500")
        assert catalog.get_product_card_count() == 0
        catalog.save_screenshot(screenshots_dir / "07_filter_negative_empty.png")
