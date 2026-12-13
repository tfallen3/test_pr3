"""Page Object for the Home Page and top-level navigation of tehnomaks.ru."""
from __future__ import annotations

from .base_page import BasePage


class HomePage(BasePage):
    SECTION_URLS = {
        "catalog": "/catalog",
        "noutbuki": "/catalog/section/noutbuki",
        "smartfony": "/catalog/section/smartfony-i-gadzhety",
        "servery": "/catalog/section/servery-i-seti",
        "aksessuary": "/catalog/section/aksessuary",
    }

    def open_home(self) -> "HomePage":
        self.open("/")
        return self

    def open_section(self, section_key: str) -> "HomePage":
        self.open(self.SECTION_URLS[section_key])
        return self

    def open_basket(self) -> None:
        self.open("/basket")
