# -*- coding: utf-8 -*-
import allure
import pytest
import time
from selenium.webdriver.common.by import By  # 添加这行导入
from pages.home_page import HomePage
from pages.search_page import SearchPage

@allure.feature("搜索功能")
class TestSearch:
    """搜索功能测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        self.driver = driver
        self.home_page = HomePage(self.driver)
        self.search_page = SearchPage(self.driver)
        self.driver.get("http://localhost")

    @allure.story("有效搜索")
    @allure.title("测试搜索存在的商品")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("product_key", ["iphone", "macbook", "apple_cinema"])
    def test_search_valid_product(self, test_data, product_key):
        """测试搜索存在的商品 - 数据驱动"""
        product = test_data["products"][product_key]
        self.home_page.search(product["keyword"])
        time.sleep(2)

        # 验证搜索结果包含预期商品
        assert product["expected_in_cart"] in self.driver.page_source

    @allure.story("无效搜索")
    @allure.title("测试搜索不存在的商品")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("invalid_keyword", [
        "xxxxxxxxxxxxx",
        "!@#$%^&*()",
        "zzzzzzzzzzzzz",
        "qwertyuiopasdfghjkl"
    ])
    def test_search_invalid_product(self, invalid_keyword):
        """测试搜索不存在的商品 - 数据驱动"""
        self.home_page.search(invalid_keyword)
        time.sleep(2)

        # 检查是否有"无结果"提示
        no_result_text = self.driver.find_elements(By.XPATH,
                                                   "//p[contains(text(), 'No product') or contains(text(), '没有商品')]")

        # 检查商品数量
        products = self.driver.find_elements(By.CSS_SELECTOR, ".product-layout, .product-thumb, [class*='product']")

        print(f"搜索关键词: '{invalid_keyword}', 找到商品数量: {len(products)}")

        # 断言：没有商品 或 有无结果提示
        assert len(products) == 0 or len(no_result_text) > 0, \
            f"搜索 '{invalid_keyword}' 应该返回0个结果，实际找到 {len(products)} 个商品"

    @allure.story("无效搜索")
    @allure.title("测试搜索空商品")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_empty_keyword(self):
        """测试空关键词搜索"""
        self.home_page.search("")

        time.sleep(2)

        # 空搜索应该停留在搜索页面或显示提示
        assert "route=product/search" in self.driver.current_url, "应该跳转到搜索页面"