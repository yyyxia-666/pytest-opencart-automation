# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class SearchPage(BasePage):
    """搜索结果页对象"""

    # 定位器
    PRODUCT_LIST = (By.CSS_SELECTOR, ".product-layout")
    FIRST_PRODUCT = (By.CSS_SELECTOR, ".product-layout:first-child")
    PRODUCT_TITLE = (By.CSS_SELECTOR, ".product-thumb h4 a")
    ADD_TO_CART_BUTTON = (By.CSS_SELECTOR, ".product-thumb button[onclick*='cart.add']")
    NO_RESULT_MESSAGE = (By.XPATH, "//p[contains(text(), 'No product that matches')]")
    SORT_DROPDOWN = (By.ID, "input-sort")

    def get_product_count(self):
        """获取搜索结果中的商品数量"""
        products = self.driver.find_elements(*self.PRODUCT_LIST)
        return len(products)

    def get_first_product_title(self):
        """获取第一个商品的名称"""
        return self.get_text(self.PRODUCT_TITLE)

    def add_first_product_to_cart(self):
        """将第一个商品加入购物车"""
        self.click(self.ADD_TO_CART_BUTTON)

    def has_no_result(self):
        """是否显示无结果提示"""
        return self.is_element_visible(self.NO_RESULT_MESSAGE)

    def sort_by(self, value):
        """按指定条件排序"""
        self.click(self.SORT_DROPDOWN)
        sort_option = (By.CSS_SELECTOR, f"option[value='{value}']")
        self.click(sort_option)