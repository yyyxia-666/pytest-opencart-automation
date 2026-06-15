# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
import time


class RegisterPage(BasePage):
    """用户注册页面对象"""

    # ========== 定位器 ==========

    # 表单字段
    FIRSTNAME = (By.ID, "input-firstname")
    LASTNAME = (By.ID, "input-lastname")
    EMAIL = (By.ID, "input-email")
    PASSWORD = (By.ID, "input-password")

    # 订阅选项（复选框）
    NEWSLETTER = (By.ID, "input-newsletter")

    # 隐私协议复选框
    PRIVACY_AGREE = (By.NAME, "agree")

    # 提交按钮
    SUBMIT_BTN = (By.XPATH, "//button[text()='Continue']")

    # 成功消息
    SUCCESS_MESSAGE = (By.XPATH, "//h1[contains(text(), 'Your Account Has Been Created')]")

    # 错误消息
    ERROR_MESSAGE = (By.XPATH, "//div[contains(@class, 'alert-danger')]")

    # ========== 页面方法 ==========

    def open_register_page(self):
        """打开注册页面"""
        print("[DEBUG] 打开注册页面")
        self.driver.get("http://localhost/index.php?route=account/register")
        time.sleep(2)

        # 禁用 HTML5 表单验证 - 只在这个页面上执行
        try:
            self.driver.execute_script("""
                // 给所有表单添加 novalidate 属性
                var forms = document.querySelectorAll('form');
                forms.forEach(function(form) {
                    form.setAttribute('novalidate', 'novalidate');
                });
                // 覆盖验证函数
                HTMLFormElement.prototype.checkValidity = function() { return true; };
                HTMLInputElement.prototype.checkValidity = function() { return true; };
            """)
            print("[DEBUG] 已禁用 HTML5 表单验证")
        except Exception as e:
            print(f"[DEBUG] 禁用验证失败: {e}")

    def fill_register_form(self, user_data):
        """填写注册表单"""
        print("[DEBUG] 填写注册表单")

        self.input_text(self.FIRSTNAME, user_data["firstname"])
        self.input_text(self.LASTNAME, user_data["lastname"])

        # 填写邮箱并触发 blur 事件，让浏览器验证
        email_input = self.driver.find_element(*self.EMAIL)
        email_input.clear()
        email_input.send_keys(user_data["email"])
        # 触发 blur 事件，让浏览器显示验证提示
        self.driver.execute_script("arguments[0].blur();", email_input)
        time.sleep(0.5)

        self.input_text(self.PASSWORD, user_data["password"])

        # 订阅选项（复选框）
        if user_data.get("newsletter", False):
            newsletter = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.NEWSLETTER)
            )
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", newsletter)
            time.sleep(0.5)
            if not newsletter.is_selected():
                self.driver.execute_script("arguments[0].click();", newsletter)
                print("[DEBUG] 已勾选订阅选项")

        print("[DEBUG] 表单填写完成")

    def agree_and_submit(self):
        """同意协议并提交 - 捕获 AJAX 响应"""
        print("[DEBUG] 同意隐私协议")
        time.sleep(1)

        # 滚动到页面底部
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)

        # 同意隐私协议
        try:
            agree_checkbox = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.PRIVACY_AGREE)
            )
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", agree_checkbox)
            time.sleep(0.5)
            if not agree_checkbox.is_selected():
                self.driver.execute_script("arguments[0].click();", agree_checkbox)
                print("[DEBUG] 已同意隐私协议")
        except Exception as e:
            print(f"[DEBUG] 同意协议失败: {e}")

        time.sleep(0.5)

        # 在提交前添加拦截 AJAX 响应的 JavaScript
        print("[DEBUG] 设置 AJAX 响应拦截器")
        self.driver.execute_script("""
            window.ajaxResponse = null;
            var originalFetch = window.fetch;
            window.fetch = function(...args) {
                return originalFetch.apply(this, args).then(response => {
                    return response.clone().text().then(text => {
                        window.ajaxResponse = text;
                        return response;
                    });
                });
            };

            // 拦截 XMLHttpRequest
            var originalXHROpen = XMLHttpRequest.prototype.open;
            XMLHttpRequest.prototype.open = function() {
                this.addEventListener('load', function() {
                    if (this.responseText) {
                        window.ajaxResponse = this.responseText;
                    }
                });
                return originalXHROpen.apply(this, arguments);
            };
        """)

        # 点击提交按钮
        print("[DEBUG] 提交注册")
        try:
            submit_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.SUBMIT_BTN)
            )
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
            time.sleep(0.5)
            submit_btn.click()
            print("[DEBUG] 已点击提交按钮")
        except Exception as e:
            print(f"[DEBUG] 点击提交失败: {e}")

        # 等待 AJAX 响应
        time.sleep(3)

        # 获取拦截到的 AJAX 响应
        ajax_response = self.driver.execute_script("return window.ajaxResponse;")
        if ajax_response:
            print(f"[DEBUG] AJAX 响应: {ajax_response}")
            try:
                import json
                data = json.loads(ajax_response)
                if "error" in data:
                    if isinstance(data["error"], dict):
                        for field, msg in data["error"].items():
                            self._last_error = msg
                            return msg
                    else:
                        self._last_error = data["error"]
                        return data["error"]
            except:
                pass

    def get_error_message(self):
        """获取错误提示"""
        time.sleep(1)

        # 如果有上次捕获的错误消息
        if hasattr(self, '_last_error') and self._last_error:
            msg = self._last_error
            self._last_error = None
            print(f"[DEBUG] 返回捕获的错误: {msg}")
            return msg

        # 检查页面上的错误元素
        error_selectors = [
            (By.XPATH, "//div[contains(@class, 'alert-danger')]"),
            (By.XPATH, "//*[contains(text(), 'Warning:')]"),
            (By.XPATH, "//*[contains(text(), 'must be between')]"),
            (By.XPATH, "//*[contains(text(), 'already registered')]"),
        ]

        for selector in error_selectors:
            try:
                elements = self.driver.find_elements(*selector)
                for element in elements:
                    if element.is_displayed():
                        error_text = element.text
                        if error_text:
                            print(f"[DEBUG] 找到错误消息: {error_text}")
                            return error_text
            except:
                continue

        return ""

    def is_register_successful(self):
        """验证注册是否成功"""
        return self.is_element_visible(self.SUCCESS_MESSAGE)

    def get_error_message(self):
        """获取错误提示"""
        time.sleep(1)

        # 等待页面稳定
        try:
            WebDriverWait(self.driver, 5).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        except:
            pass

        # 尝试多种错误消息定位器
        error_selectors = [
            (By.XPATH, "//div[contains(@class, 'alert-danger')]"),
            (By.XPATH, "//div[contains(@class, 'alert')]"),
            (By.XPATH, "//*[contains(text(), 'Warning:')]"),
            (By.XPATH, "//*[contains(text(), 'must be between')]"),
            (By.XPATH, "//*[contains(text(), 'already registered')]"),
        ]

        for selector in error_selectors:
            try:
                elements = self.driver.find_elements(*selector)
                for element in elements:
                    if element.is_displayed():
                        error_text = element.text
                        if error_text:
                            print(f"[DEBUG] 找到错误消息: {error_text}")
                            return error_text
            except:
                continue

        # 检查 URL 是否变化（注册成功会跳转）
        current_url = self.driver.current_url
        if "success" in current_url:
            return "SUCCESS"

        return ""

    def register(self, user_data):
        """完整的注册流程"""
        self.fill_register_form(user_data)
        self.agree_and_submit()