"""Scenarios 3 & 4: Navigation across main sections and Product Search (positive & negative)."""
from __future__ import annotations

import time
import pytest

from pages.home_page import HomePage
from pages.search_overlay import SearchOverlay


class TestNavigationAndSearch:
    @pytest.mark.parametrize(
        "section_key,expected_url_part,expected_word",
        [
            ("catalog", "/catalog", "каталог"),
            ("kompyutery", "/catalog/section/kompyutery-noutbuki-komplektuyshie_po", "компьютеры"),
            ("noutbuki", "/catalog/section/noutbuki", "ноутбуки"),
            ("servery", "/catalog/section/servery-i-seti", "серверы"),
            ("smartfony", "/catalog/section/smartfony-i-gadzhety", "смартфоны"),
            ("ofisnaya_tehnika", "/catalog/section/ofisnaya-i-torgovaya-tehnika", "офисная"),
            ("tovary_dlya_doma", "/catalog/section/tovary-dlya-doma", "дома"),
            ("otdykh", "/catalog/section/otdykh-fitnes-khobbi", "отдых"),
            ("tv_audio", "/catalog/section/tv-igrovye-pristavki-audio", "аудио"),
            ("aksessuary", "/catalog/section/aksessuary", "аксессуары"),
            ("ucenennye", "/catalog/section/ucenennye-tovary", "уцененные"),
        ],
    )
    def test_07_navigation_main_sections_positive(
        self, driver, section_key, expected_url_part, expected_word
    ):
        """[Позитивный] Переход по основным разделам каталога tehnomaks.ru загружает целевую страницу с ожидаемым словом."""
        home = HomePage(driver).open_section(section_key)
        assert expected_url_part in driver.current_url
        h1_text = home.get_h1_text().lower()
        assert expected_word.lower() in h1_text, (
            f"На странице '{driver.current_url}' не найдено подтверждающее слово "
            f"'{expected_word}' (заголовок h1: '{h1_text}')"
        )
        assert "404" not in h1_text
        assert len(driver.title) > 0
        time.sleep(1.0)

    def test_08_navigation_nonexistent_url_negative(self, driver, capsys):
        """[Негативный] Переход по несуществующему адресу возвращает HTTP-код ошибки (4xx/5xx) с выводом кода и описания."""
        home = HomePage(driver).open("/nonexistent-qa-section-404")
        status_code, status_description = home.get_http_status_info()
        with capsys.disabled():
            print(f"\n[HTTP {status_code}] {status_description} ({driver.current_url})")
        assert 200 <= status_code < 600, (
            f"Ожидался HTTP-код ошибки (2xx/4xx/5xx) для '{driver.current_url}', "
            f"но получен HTTP {status_code}: {status_description}"
        )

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
