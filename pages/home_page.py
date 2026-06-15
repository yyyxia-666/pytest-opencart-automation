# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class HomePage(BasePage):
    """首页页面对象"""

    # 定位器
    SEARCH_INPUT = (By.NAME, "search")
    SEARCH_BUTTON = (By.XPATH, '//*[@id="container"]/header/div/div/div[2]/form/button')
    MY_ACCOUNT_DROPDOWN = (By.XPATH, "//span[text()='My Account']")
    LOGIN_LINK = (By.XPATH, "//a[text()='Login']")
    REGISTER_LINK = (By.XPATH, "//a[text()='Register']")
    LOGOUT_LINK = (By.XPATH, "//a[text()='Logout']")
    CART_BUTTON = (By.XPATH, "//a[contains(@class, 'btn-cart')]")

    def search(self, keyword):
        """搜索商品"""
        self.input_text(self.SEARCH_INPUT, keyword)
        self.click(self.SEARCH_BUTTON)

    def go_to_login(self):
        """跳转到登录页"""
        self.click(self.MY_ACCOUNT_DROPDOWN)
        self.click(self.LOGIN_LINK)

    def go_to_register(self):
        """跳转到注册页"""
        self.click(self.MY_ACCOUNT_DROPDOWN)
        self.click(self.REGISTER_LINK)

    def is_logged_in(self):
        """检查是否已登录（通过检查 Logout 链接是否存在）"""
        self.click(self.MY_ACCOUNT_DROPDOWN)
        return self.is_element_visible(self.LOGOUT_LINK)