# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class LoginPage(BasePage):
    """登录页面对象 - 适配你的 OpenCart 版本"""

    # ========== 页面元素定位器 ==========
    # 邮箱和密码
    EMAIL_INPUT = (By.ID, "input-email")
    PASSWORD_INPUT = (By.ID, "input-password")

    # 登录按钮 - 根据你提供的 HTML 修改
    LOGIN_BUTTON = (By.XPATH, "//button[@type='submit' and contains(text(), 'Login')]")

    # 首页菜单
    MY_ACCOUNT_DROPDOWN = (By.XPATH, "//span[text()='My Account']")
    LOGIN_LINK = (By.XPATH, "//a[text()='Login']")
    LOGOUT_LINK = (By.XPATH, "//a[text()='Logout']")

    # 成功标志
    ACCOUNT_PAGE_TITLE = (By.XPATH, "//h2[text()='My Account']")

    # 错误提示
    ERROR_MESSAGE = (By.XPATH, "//div[contains(@class, 'alert-danger')]")

    # ========== 页面业务方法 ==========
    def open_login_page(self):
        """从首页点击登录链接"""
        self.click(self.MY_ACCOUNT_DROPDOWN)
        self.click(self.LOGIN_LINK)

    def login(self, email, password):
        """执行登录操作"""
        import time
        from selenium.webdriver.support import expected_conditions as EC

        print(f"[DEBUG] 登录: email={email}")

        # 等待页面加载完成
        time.sleep(1)

        # 输入邮箱和密码
        self.input_text(self.EMAIL_INPUT, email)
        self.input_text(self.PASSWORD_INPUT, password)

        # 等待登录按钮可点击
        login_btn = self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON))

        # 滚动到登录按钮位置
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", login_btn)
        time.sleep(0.5)

        # 方法1：尝试普通点击
        try:
            login_btn.click()
            print("[DEBUG] 普通点击登录按钮")
        except:
            # 方法2：使用 JavaScript 点击
            self.driver.execute_script("arguments[0].click();", login_btn)
            print("[DEBUG] JS点击登录按钮")

        time.sleep(2)  # 等待登录完成

    def is_login_successful(self):
        """验证是否登录成功"""
        # 等待 URL 包含 account 或 页面出现 My Account 标题
        return "account" in self.driver.current_url or self.is_element_visible(self.ACCOUNT_PAGE_TITLE)

    def get_error_message(self):
        """获取错误提示文本"""
        return self.get_text(self.ERROR_MESSAGE)

    def logout(self):
        """退出登录"""
        self.click(self.MY_ACCOUNT_DROPDOWN)
        self.click(self.LOGOUT_LINK)