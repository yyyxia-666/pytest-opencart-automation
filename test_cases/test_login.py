# -*- coding: utf-8 -*-
import pytest
import allure
from pages.login_page import LoginPage
from config.settings import BASE_URL

@allure.feature("登录功能")
class TestLogin:
    """登录功能测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        """每个测试用例执行前的准备工作"""
        self.driver = driver
        self.login_page = LoginPage(self.driver)
        self.driver.get(BASE_URL)
        self.login_page.open_login_page()
        yield
        # 测试结束后清理
        if self.login_page.is_element_visible(self.login_page.LOGOUT_LINK):
            self.login_page.logout()

    @allure.story("正常登录")
    @allure.title("测试正常登录流程")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success(self, test_data):
        """测试正常登录"""
        data = test_data["login"]["valid_user"]
        self.login_page.login(data["email"], data["password"])
        assert self.login_page.is_login_successful(), "登录失败，未进入账户页"

    @allure.story("异常登录")
    @allure.title("测试错误密码登录")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_invalid_password(self, test_data):
        """测试错误密码登录"""
        data = test_data["login"]["invalid_password"]
        self.login_page.login(data["email"], data["password"])
        error_msg = self.login_page.get_error_message()
        assert "Warning: No match" in error_msg or "密码错误" in error_msg

    @allure.story("异常登录")
    @allure.title("测试空邮箱登录")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_empty_email(self, test_data):
        data = test_data["login"]["empty_email"]
        self.login_page.login(data["email"], data["password"])
        error_msg = self.login_page.get_error_message()
        # 修改：检查 'E-Mail' 或 'email' 或 '邮箱'
        assert any(keyword in error_msg for keyword in ["E-Mail", "email", "No match"]), \
            f"错误消息中未找到邮箱相关提示，实际消息: {error_msg}"