# -*- coding: utf-8 -*-
import pytest
import time
from pages.register_page import RegisterPage


class TestRegister:
    """用户注册功能测试 - 数据驱动"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        self.driver = driver
        self.register_page = RegisterPage(self.driver)

    def test_register_success(self, test_data):
        """测试成功注册新用户 - 数据驱动"""
        print("\n========== 开始注册测试 ==========")

        user_data = test_data["register"]["valid_user"].copy()
        user_data["email"] = f"{user_data['email_prefix']}_{int(time.time())}@example.com"

        self.register_page.open_register_page()
        self.register_page.fill_register_form(user_data)
        self.register_page.agree_and_submit()

        assert self.register_page.is_register_successful(), "注册应该成功"

        print(f"========== 注册测试通过: {user_data['email']} ==========")

    def test_register_with_existing_email(self, test_data):
        """测试使用已存在的邮箱注册"""
        print("\n========== 测试重复邮箱注册 ==========")

        # 先注册一个用户
        user_data = test_data["register"]["valid_user"].copy()
        user_data["email"] = f"existing_{int(time.time())}@example.com"

        self.register_page.open_register_page()
        self.register_page.fill_register_form(user_data)
        self.register_page.agree_and_submit()
        assert self.register_page.is_register_successful()
        time.sleep(2)

        # 关键：重新打开注册页面（清除之前的会话）
        self.driver.delete_all_cookies()  # 清除 cookies
        time.sleep(1)
        self.register_page.open_register_page()  # 重新打开
        time.sleep(1)

        # 用同一个邮箱再次注册
        self.register_page.fill_register_form(user_data)
        self.register_page.agree_and_submit()
        time.sleep(2)

        error_msg = self.register_page.get_error_message()
        print(f"[DEBUG] 错误消息: {error_msg}")
        assert "already registered" in error_msg.lower() or "exist" in error_msg.lower() or "warning" in error_msg.lower(), \
            f"应该提示邮箱已存在，实际: {error_msg}"

    @pytest.mark.parametrize("scenario_name", [
        "missing_firstname",
        "missing_lastname",
        "invalid_email",
        "short_password"
    ])
    def test_register_invalid_data(self, test_data, scenario_name):
        """测试无效注册数据 - 参数化数据驱动"""
        print(f"\n========== 测试无效场景: {scenario_name} ==========")

        # 从 YAML 获取测试场景数据
        scenario = None
        for s in test_data["register"]["invalid_scenarios"]:
            if s["name"] == scenario_name:
                scenario = s
                break

        if not scenario:
            pytest.fail(f"未找到场景: {scenario_name}")

        # 准备测试数据
        user_data = {
            "firstname": scenario["firstname"],
            "lastname": scenario["lastname"],
            "password": scenario["password"],
            "newsletter": scenario.get("newsletter", False)
        }

        # 处理邮箱
        if "email_prefix" in scenario:
            user_data["email"] = f"{scenario['email_prefix']}_{int(time.time())}@example.com"
        else:
            user_data["email"] = scenario.get("email", "")

        self.register_page.open_register_page()
        self.register_page.fill_register_form(user_data)

        # 提交并捕获可能的 Alert
        alert_text = self.register_page.agree_and_submit()

        # 如果有 Alert，用 Alert 内容作为错误消息
        if alert_text:
            error_msg = alert_text
        else:
            error_msg = self.register_page.get_error_message()

        print(f"[DEBUG] 获取到的错误消息: '{error_msg}'")

        expected_keyword = scenario["expected_error_keyword"]
        assert expected_keyword.lower() in error_msg.lower(), \
            f"应该提示 '{expected_keyword}' 相关错误，实际: '{error_msg}'"