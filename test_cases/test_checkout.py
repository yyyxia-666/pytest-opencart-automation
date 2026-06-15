# -*- coding: utf-8 -*-
import pytest
import time
from selenium.webdriver.common.by import By
from pages.home_page import HomePage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage


class TestCheckout:
    """结算流程测试 - 数据驱动"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        """每个测试用例执行前的准备工作"""
        self.driver = driver
        self.home_page = HomePage(self.driver)
        self.cart_page = CartPage(self.driver)
        self.checkout_page = CheckoutPage(self.driver)

        # 打开首页
        self.driver.get("http://localhost")

        # 清空购物车
        self._clear_cart()

        # 添加商品到购物车
        self._add_product_to_cart("iPhone")

        yield

        # 测试后清空购物车
        self._clear_cart()

    def _clear_cart(self):
        """清空购物车"""
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)
        if not self.cart_page.is_cart_empty():
            self.cart_page.clear_cart()
            time.sleep(1)

    def _add_product_to_cart(self, keyword):
        """添加商品到购物车"""
        self.driver.get("http://localhost")
        self.home_page.search(keyword)
        time.sleep(2)

        add_buttons = self.driver.find_elements(By.CSS_SELECTOR,
                                                "button[formaction*='cart.add'], button[aria-label='Add to Cart']")

        if add_buttons:
            self.driver.execute_script("arguments[0].click();", add_buttons[0])
            time.sleep(2)
            print(f"[DEBUG] 已添加商品: {keyword}")

    # 数据驱动：两种结算模式
    @pytest.mark.parametrize("scenario_key", ["guest_checkout", "register_checkout"])
    def test_checkout_flow(self, test_data, scenario_key):
        """测试结算流程 - 数据驱动（支持访客/注册用户）"""
        scenario = test_data["checkout"]["test_scenarios"][scenario_key]
        print(f"\n========== 开始测试: {scenario['description']} ==========")

        # 1. 进入购物车并点击结算
        self.driver.get("http://localhost/index.php?route=checkout/cart")
        time.sleep(2)
        self.cart_page.go_to_checkout()
        time.sleep(3)

        # 2. 根据用户类型选择对应的单选按钮
        if scenario["user_type"] == "guest":
            self.checkout_page.select_guest_checkout()
        else:
            self.checkout_page.select_register_account()
        time.sleep(1)

        # 3. 准备用户数据（动态邮箱避免重复）
        user_info = test_data["checkout"][f"{scenario['user_type']}_user"]
        email = f"{user_info['email_prefix']}_{int(time.time())}@example.com"

        user_data = {
            "firstname": user_info["firstname"],
            "lastname": user_info["lastname"],
            "email": email
        }

        # 4. 填写个人信息
        self.checkout_page.fill_personal_info(user_data)
        time.sleep(1)

        # 5. 填写配送地址
        address_data = test_data["checkout"]["shipping_address"]
        self.checkout_page.fill_shipping_address(address_data)
        time.sleep(1)

        # 6. 如果是注册用户，填写密码
        if scenario["has_password"]:
            self.checkout_page.fill_password(user_info["password"])
            time.sleep(1)

        # 7. 同意隐私协议
        self.checkout_page.agree_to_privacy()
        time.sleep(1)

        # 8. 点击 Continue 保存
        self.checkout_page.save_info_and_continue()
        time.sleep(2)

        # 9. 选择配送方式和支付方式
        self.checkout_page.select_shipping_method()
        self.checkout_page.select_payment_method()

        # 10. 确认订单
        self.checkout_page.confirm_final_order()

        # 11. 验证成功
        assert self.checkout_page.is_order_successful(), f"{scenario['description']}失败"

        print(f"========== {scenario['description']}测试通过 ==========")