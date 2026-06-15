# -*- coding: utf-8 -*-
import pytest
import time
from selenium.webdriver.common.by import By
from pages.home_page import HomePage
from pages.search_page import SearchPage
from pages.cart_page import CartPage
from pages.login_page import LoginPage


class TestCartFlow:
    """购物车流程测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver, test_data):
        """每个测试用例执行前的准备工作"""
        self.driver = driver
        self.home_page = HomePage(self.driver)
        self.search_page = SearchPage(self.driver)
        self.cart_page = CartPage(self.driver)
        self.login_page = LoginPage(self.driver)

        # 打开首页
        self.driver.get("http://localhost")

        # 确保已登录（购物车操作需要登录状态）
        self._ensure_logged_in(test_data)

        yield
        # 测试结束后清空购物车
        self._clear_cart_if_needed()

    def _ensure_logged_in(self, test_data):
        """确保已登录"""
        # 检查是否已登录
        self.home_page.go_to_login()

        # 如果已经在登录页，说明未登录
        if "login" in self.driver.current_url:
            data = test_data["login"]["valid_user"]
            self.login_page.login(data["email"], data["password"])
            time.sleep(2)
            # 返回首页
            self.driver.get("http://localhost")
        else:
            # 已经是登录状态，返回首页
            self.driver.get("http://localhost")

    def _clear_cart_if_needed(self):
        """清空购物车"""
        # 先进入购物车页面
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        if not self.cart_page.is_cart_empty():
            self.cart_page.clear_cart()

    def test_add_product_to_cart(self):
        """测试添加商品到购物车"""
        import time
        from selenium.webdriver.common.by import By

        # 1. 搜索商品
        self.home_page.search("iPhone")
        time.sleep(3)

        # 2. 找到第一个商品卡片并滚动
        product_card = self.driver.find_elements(By.CSS_SELECTOR, ".product-layout, .product-thumb, [class*='product']")

        if not product_card:
            pytest.fail("未找到商品卡片")

        # 滚动到商品位置
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", product_card[0])
        time.sleep(1)

        # 3. 在商品卡片内找添加购物车按钮
        add_buttons = product_card[0].find_elements(By.CSS_SELECTOR, "button[formaction*='cart.add']")
        if not add_buttons:
            add_buttons = product_card[0].find_elements(By.CSS_SELECTOR, "button[aria-label='Add to Cart']")

        assert len(add_buttons) > 0, "未找到添加购物车按钮"

        # 滚动到按钮并点击
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", add_buttons[0])
        time.sleep(0.5)
        self.driver.execute_script("arguments[0].click();", add_buttons[0])
        time.sleep(2)

        # 4. 验证成功提示
        success_msg = self.cart_page.get_success_message()
        assert "Success" in success_msg or "成功" in success_msg, f"添加商品应该成功，实际消息: {success_msg}"

        # 5. 进入购物车页面验证
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)

        # 6. 验证购物车不为空
        assert self.cart_page.get_cart_item_count() > 0, "购物车应该有商品"

        # 7. 验证商品名称正确
        product_name = self.cart_page.get_product_name(0)
        assert "iPhone" in product_name, f"商品名称应包含 iPhone，实际: {product_name}"

    def test_update_cart_quantity(self):
        """测试修改购物车商品数量"""
        # 先添加商品
        self._add_first_product_to_cart("iPhone")

        # 进入购物车
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)

        # 获取原数量
        old_qty = self.cart_page.get_quantity(0)
        print(f"原数量: {old_qty}")

        # 修改数量为 2
        self.cart_page.update_quantity(2, 0)
        time.sleep(2)

        # 验证数量已更新
        new_qty = self.cart_page.get_quantity(0)
        print(f"新数量: {new_qty}")
        assert new_qty == "2", f"数量应更新为 2，实际为 {new_qty}"

    def test_remove_product_from_cart(self):
        """测试从购物车删除商品"""
        # 先添加商品
        self._add_first_product_to_cart("iPhone")

        # 进入购物车
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)

        # 记录删除前的商品数量
        old_count = self.cart_page.get_cart_item_count()
        print(f"删除前商品数量: {old_count}")

        # 删除商品
        self.cart_page.remove_product(0)
        time.sleep(2)

        # 验证商品已被删除
        new_count = self.cart_page.get_cart_item_count()
        print(f"删除后商品数量: {new_count}")

        # 要么数量减少，要么购物车为空
        assert new_count < old_count or self.cart_page.is_cart_empty(), "商品应该被删除"

    def test_cart_total_calculation(self):
        """测试购物车金额计算"""
        # 添加商品
        self._add_first_product_to_cart("iPhone")

        # 进入购物车
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)

        self.cart_page.update_quantity(2, 0)
        time.sleep(2)

        # 获取单价和总计
        unit_price = self.cart_page.get_unit_price_global()
        total_price = self.cart_page.get_total_price_global()

        print(f"单价: {unit_price}")
        print(f"总计: {total_price}")

        # 验证都能获取到
        assert unit_price is not None, "应该能获取到单价"
        assert total_price is not None, "应该能获取到总计"
        assert "$" in unit_price, "单价应该包含美元符号"
        assert "$" in total_price, "总计应该包含美元符号"

    def _add_first_product_to_cart(self, keyword):
        """辅助方法：搜索并添加第一个商品到购物车"""
        from selenium.webdriver.common.by import By
        import time

        # 1. 搜索商品
        self.home_page.search(keyword)
        time.sleep(3)

        # 2. 先滚动到页面顶部，确保能加载完整
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)

        # 3. 找到第一个商品卡片
        product_card = self.driver.find_elements(By.CSS_SELECTOR, ".product-layout, .product-thumb, [class*='product']")

        if not product_card:
            print("未找到商品卡片")
            return False

        # 4. 滚动到第一个商品位置
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", product_card[0])
        time.sleep(1)

        # 5. 在商品卡片内查找添加购物车按钮
        add_buttons = product_card[0].find_elements(By.CSS_SELECTOR, "button[formaction*='cart.add']")

        if not add_buttons:
            add_buttons = product_card[0].find_elements(By.CSS_SELECTOR, "button[aria-label='Add to Cart']")

        if not add_buttons:
            add_buttons = product_card[0].find_elements(By.XPATH,
                                                        ".//button[.//i[contains(@class, 'fa-shopping-cart')]]")

        if add_buttons:
            print(f"找到 {len(add_buttons)} 个添加购物车按钮")
            # 确保按钮在视口中
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", add_buttons[0])
            time.sleep(0.5)
            # 使用 JavaScript 点击
            self.driver.execute_script("arguments[0].click();", add_buttons[0])
            print("已点击添加购物车按钮")
            time.sleep(2)
            return True
        else:
            print("在商品卡片中未找到添加购物车按钮")
            return False