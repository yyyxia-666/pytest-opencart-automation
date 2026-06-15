# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
import time


class CheckoutPage(BasePage):
    """结算页面 - 完整三步流程"""

    # ========== 定位器 ==========

    # 用户类型
    # 用户类型单选按钮
    GUEST_CHECKOUT_RADIO = (By.ID, "input-guest")  # value='0'
    REGISTER_RADIO = (By.ID, "input-register")  # value='1'

    # 个人信息
    FIRSTNAME = (By.NAME, "firstname")
    LASTNAME = (By.NAME, "lastname")
    EMAIL = (By.NAME, "email")

    # 配送地址（注意 name 带有 shipping_ 前缀）
    SHIPPING_ADDRESS_1 = (By.NAME, "shipping_address_1")
    SHIPPING_CITY = (By.NAME, "shipping_city")
    SHIPPING_POSTCODE = (By.NAME, "shipping_postcode")
    SHIPPING_COUNTRY = (By.NAME, "shipping_country_id")
    SHIPPING_REGION = (By.NAME, "shipping_zone_id")

    # 密码字段（在配送地址下面）
    PASSWORD = (By.ID, "input-password")

    # 隐私协议
    PRIVACY_AGREE = (By.NAME, "agree")

    # 第一步的提交按钮
    CONTINUE_BTN = (By.XPATH, "//button[text()='Continue']")

    # 物流和支付方式的 Choose 按钮
    SHIPPING_CHOOSE_BTN = (By.XPATH, "//button[text()='Choose']")
    PAYMENT_CHOOSE_BTN = (By.XPATH, "//button[text()='Choose']")

    # 最终确认订单按钮
    CONFIRM_ORDER_BTN = (By.XPATH, "//button[text()='Confirm Order']")

    # 成功页面
    SUCCESS_TITLE = (By.XPATH, "//h1[contains(text(), 'Your order has been placed')]")

    # ========== 辅助方法 ==========
    def _scroll_to_bottom(self):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.5)

    def _wait_and_click(self, locator, timeout=10):
        element = WebDriverWait(self.driver, timeout).until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].click();", element)

    # ========== 第一步：填写并保存 ==========
    def select_guest_checkout(self):
        print("[DEBUG] 选择访客结算")
        guest_radio = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(self.GUEST_CHECKOUT_RADIO))
        self.driver.execute_script("arguments[0].click();", guest_radio)

    def select_register_account(self):
        """选择注册账户模式（如果还没选中）"""
        print("[DEBUG] 检查注册账户模式")

        # 滚动到用户类型选项
        self.driver.execute_script("window.scrollBy(0, 300);")
        time.sleep(1)

        # 检查是否已经选中
        try:
            register_radio = self.driver.find_element(By.ID, "input-register")
            is_checked = register_radio.get_attribute("checked")

            if is_checked:
                print("[DEBUG] 注册账户模式已选中，无需操作")
            else:
                # 没选中才点击
                self.driver.execute_script("arguments[0].click();", register_radio)
                print("[DEBUG] 已选择注册账户模式")
        except Exception as e:
            print(f"[DEBUG] 选择注册账户失败: {e}")

    def fill_personal_info(self, user_data):
        """填写个人信息"""
        print("[DEBUG] 填写个人信息")

        self.driver.find_element(*self.FIRSTNAME).send_keys(user_data["firstname"])
        self.driver.find_element(*self.LASTNAME).send_keys(user_data["lastname"])
        self.driver.find_element(*self.EMAIL).send_keys(user_data["email"])

        print("[DEBUG] 个人信息填写完成")

    def fill_shipping_address(self, address_data):
        """填写配送地址（使用 shipping_ 前缀的字段）"""
        print("[DEBUG] 开始填写配送地址")

        # 滚动到配送地址区域
        self.driver.execute_script("window.scrollBy(0, 400);")
        time.sleep(1)

        self.driver.find_element(*self.SHIPPING_ADDRESS_1).send_keys(address_data["address_1"])
        self.driver.find_element(*self.SHIPPING_CITY).send_keys(address_data["city"])
        self.driver.find_element(*self.SHIPPING_POSTCODE).send_keys(address_data["postcode"])

        # 选择国家
        country = self.driver.find_element(*self.SHIPPING_COUNTRY)
        country.click()
        time.sleep(0.5)
        country_option = self.driver.find_element(By.XPATH, f"//option[contains(text(), '{address_data['country']}')]")
        country_option.click()

        # 选择省份
        time.sleep(1)
        region = self.driver.find_element(*self.SHIPPING_REGION)
        region.click()
        time.sleep(0.5)
        region_option = self.driver.find_element(By.XPATH, f"//option[contains(text(), '{address_data['region']}')]")
        region_option.click()

        print("[DEBUG] 配送地址填写完成")

    def fill_password(self, password):
        """填写密码（在配送地址下面）"""
        print("[DEBUG] 填写密码")

        # 滚动到密码字段
        self.driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(1)

        password_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(self.PASSWORD)
        )
        password_input.send_keys(password)
        print("[DEBUG] 密码填写完成")

    def agree_to_privacy(self):
        """同意隐私协议"""
        print("[DEBUG] 同意隐私协议")
        self._scroll_to_bottom()
        agree = self.driver.find_element(*self.PRIVACY_AGREE)
        self.driver.execute_script("arguments[0].click();", agree)

    def save_info_and_continue(self):
        """点击 Continue 保存信息"""
        print("[DEBUG] 提交表单信息")
        self._wait_and_click(self.CONTINUE_BTN)
        time.sleep(2)
        print("[DEBUG] 信息已保存")

    # ========== 第二步：处理物流和支付 ==========
    def select_shipping_method(self):
        """选择配送方式"""
        print("[DEBUG] 选择配送方式")

        # 1. 先找到 Choose 按钮
        choose_btn = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "button-shipping-methods"))
        )

        # 2. 滚动到按钮位置（关键修复！）
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", choose_btn)
        time.sleep(1)

        # 3. 点击按钮
        try:
            choose_btn.click()
            print("[DEBUG] 已点击配送方式的 Choose 按钮")
            time.sleep(2)
        except:
            # 如果普通点击失败，用 JS 点击
            self.driver.execute_script("arguments[0].click();", choose_btn)
            print("[DEBUG] 通过 JS 点击配送方式的 Choose 按钮")
            time.sleep(2)

        # 4. 选择第一个配送方式 radio
        try:
            method_radio = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[name='shipping_method']"))
            )
            self.driver.execute_script("arguments[0].click();", method_radio)
            print("[DEBUG] 已选择配送方式")
            time.sleep(1)
        except Exception as e:
            print(f"[DEBUG] 选择配送方式失败: {e}")

        # 5. 点击 Continue 按钮确认
        try:
            continue_btn = self.driver.find_element(By.ID, "button-shipping-method")
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continue_btn)
            time.sleep(0.5)
            continue_btn.click()
            print("[DEBUG] 已点击配送方式的 Continue")
            time.sleep(2)
        except Exception as e:
            print(f"[DEBUG] 点击 Continue 失败: {e}")

    def select_payment_method(self):
        """选择支付方式"""
        print("[DEBUG] 选择支付方式")

        # 1. 找到 Choose 按钮
        choose_btn = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "button-payment-methods"))
        )

        # 2. 滚动到按钮位置
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", choose_btn)
        time.sleep(1)

        # 3. 点击按钮
        try:
            choose_btn.click()
            print("[DEBUG] 已点击支付方式的 Choose 按钮")
            time.sleep(2)
        except:
            self.driver.execute_script("arguments[0].click();", choose_btn)
            print("[DEBUG] 通过 JS 点击支付方式的 Choose 按钮")
            time.sleep(2)

        # 4. 选择支付方式
        try:
            method_radio = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[name='payment_method']"))
            )
            self.driver.execute_script("arguments[0].click();", method_radio)
            print("[DEBUG] 已选择支付方式")
            time.sleep(1)
        except Exception as e:
            print(f"[DEBUG] 选择支付方式失败: {e}")

        # 5. 点击 Continue
        try:
            continue_btn = self.driver.find_element(By.ID, "button-payment-method")
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continue_btn)
            time.sleep(0.5)
            continue_btn.click()
            print("[DEBUG] 已点击支付方式的 Continue")
            time.sleep(2)
        except Exception as e:
            print(f"[DEBUG] 点击 Continue 失败: {e}")

    # ========== 第三步：最终确认订单 ==========
    def confirm_final_order(self):
        """点击 Confirm Order 提交订单"""
        print("[DEBUG] 最终确认订单")
        self._scroll_to_bottom()
        self._wait_and_click(self.CONFIRM_ORDER_BTN)
        print("[DEBUG] 订单已提交")
        time.sleep(5)

    def is_order_successful(self):
        """验证订单是否成功"""
        current_url = self.driver.current_url
        print(f"[DEBUG] 订单成功 URL: {current_url}")
        return "success" in current_url.lower()