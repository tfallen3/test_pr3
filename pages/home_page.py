"""Page Object for the Home Page and top-level navigation of tehnomaks.ru."""
from __future__ import annotations

from .base_page import BasePage


class HomePage(BasePage):
    SECTION_URLS = {
        "catalog": "/catalog",
        "kompyutery": "/catalog/section/kompyutery-noutbuki-komplektuyshie_po",
        "noutbuki": "/catalog/section/noutbuki",
        "servery": "/catalog/section/servery-i-seti",
        "smartfony": "/catalog/section/smartfony-i-gadzhety",
        "ofisnaya_tehnika": "/catalog/section/ofisnaya-i-torgovaya-tehnika",
        "tovary_dlya_doma": "/catalog/section/tovary-dlya-doma",
        "otdykh": "/catalog/section/otdykh-fitnes-khobbi",
        "tv_audio": "/catalog/section/tv-igrovye-pristavki-audio",
        "aksessuary": "/catalog/section/aksessuary",
        "ucenennye": "/catalog/section/ucenennye-tovary",
    }

    def open_home(self) -> "HomePage":
        self.open("/")
        return self

    def open_section(self, section_key: str) -> "HomePage":
        self.open(self.SECTION_URLS[section_key])
        return self

    def open_basket(self) -> None:
        self.open("/basket")
