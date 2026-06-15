# -*- coding: utf-8 -*-
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from config.settings import HEADLESS_MODE


class DriverFactory:
    """浏览器驱动工厂类"""

    @staticmethod
    def get_driver(browser_name="chrome"):
        if browser_name.lower() == "chrome":
            options = webdriver.ChromeOptions()
            if HEADLESS_MODE:
                options.add_argument("--headless")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )
        elif browser_name.lower() == "firefox":
            options = webdriver.FirefoxOptions()
            if HEADLESS_MODE:
                options.add_argument("--headless")
            driver = webdriver.Firefox(
                service=FirefoxService(GeckoDriverManager().install()),
                options=options
            )
        else:
            raise ValueError(f"不支持的浏览器: {browser_name}")

        driver.maximize_window()
        driver.implicitly_wait(10)
        return driver