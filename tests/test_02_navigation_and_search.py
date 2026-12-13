"""Scenarios 3 & 4: Navigation across main sections and Product Search (positive & negative)."""
from __future__ import annotations

import time
import pytest

from pages.home_page import HomePage
from pages.search_overlay import SearchOverlay


class TestNavigationAndSearch:
    @pytest.mark.parametrize(
        "section_key,expected_url_part",
        [
            ("catalog", "/catalog"),
            ("noutbuki", "/catalog/section/noutbuki"),
            ("smartfony", "/catalog/section/smartfony-i-gadzhety"),
        ],
    )
    def test_07_navigation_main_sections_positive(self, driver, section_key, expected_url_part):
        """[Позитивный] Переход по основным разделам каталога tehnomaks.ru загружает целевую страницу."""
        home = HomePage(driver).open_section(section_key)
        assert expected_url_part in driver.current_url
        assert "404" not in home.get_h1_text()
        assert len(driver.title) > 0
        time.sleep(1.0)

    def test_08_navigation_nonexistent_url_negative(self, driver):
        """[Негативный] Переход по несуществующему адресу отображает страницу 404."""
        home = HomePage(driver).open("/nonexistent-qa-section-404")
        text = (home.get_h1_text() + " " + home.get_body_text()).lower()
        assert "404" in text or "не найдена" in text

    def test_09_search_existing_product_positive(self, driver, screenshots_dir):
        """[Позитивный] Поиск по запросу «ноутбук» возвращает релевантные товары в оверлее поиска."""
        search = SearchOverlay(driver).search_query("ноутбук")
        modal_text = search.get_modal_text().lower()
        assert "ноутбук" in modal_text or "macbook" in modal_text
        assert search.get_result_card_count() > 0
        search.save_screenshot(screenshots_dir / "04_search_positive.png")

    def test_10_search_nonexistent_product_negative(self, driver, screenshots_dir):
        """[Негативный] Поиск по несуществующей фразе выводит сообщение «По вашему запросу ничего не найдено»."""
        search = SearchOverlay(driver).search_query("zzz_nonexistent_product_99999")
        modal_text = search.get_modal_text().lower()
        assert "ничего не найдено" in modal_text or search.get_result_card_count() == 0
        search.save_screenshot(screenshots_dir / "05_search_negative.png")
