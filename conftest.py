# -*- coding: utf-8 -*-
import allure
import pytest
import yaml
import os
from datetime import datetime
from utils.driver_factory import DriverFactory
from config.settings import DEFAULT_BROWSER, SCREENSHOT_DIR


def pytest_addoption(parser):
    """添加命令行参数"""
    parser.addoption("--browser", action="store", default=DEFAULT_BROWSER,
                     help="浏览器类型: chrome 或 firefox")


@pytest.fixture(scope="function")
def driver(request):
    """浏览器驱动 fixture"""
    browser = request.config.getoption("--browser")
    driver = DriverFactory.get_driver(browser)
    yield driver
    driver.quit()


@pytest.fixture(scope="session")
def test_data():
    """加载测试数据"""
    data = {}
    data_dir = os.path.join(os.path.dirname(__file__), "data")

    # 分别存储不同模块的数据，避免 key 冲突
    data["login"] = {}
    data["products"] = {}
    data["checkout"] = {}
    data["register"] = {}

    # 加载用户数据（登录）
    users_file = os.path.join(data_dir, "users.yaml")
    if os.path.exists(users_file):
        with open(users_file, "r", encoding="utf-8") as f:
            data["login"] = yaml.safe_load(f)

    # 加载商品数据
    products_file = os.path.join(data_dir, "products.yaml")
    if os.path.exists(products_file):
        with open(products_file, "r", encoding="utf-8") as f:
            products_data = yaml.safe_load(f)
            data["products"] = products_data.get("products", products_data)  # 兼容两种格式

    # 加载结算数据
    checkout_file = os.path.join(data_dir, "checkout_data.yaml")
    if os.path.exists(checkout_file):
        with open(checkout_file, "r", encoding="utf-8") as f:
            data["checkout"] = yaml.safe_load(f)

    # 加载注册数据
    register_file = os.path.join(data_dir, "register_data.yaml")
    if os.path.exists(register_file):
        with open(register_file, "r", encoding="utf-8") as f:
            data["register"] = yaml.safe_load(f)

    return data



@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """失败时自动截图并附加到 Allure 报告"""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")
        if driver:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_name = f"{item.name}_{timestamp}.png"
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_name)
            driver.save_screenshot(screenshot_path)

            # 附加到 Allure 报告
            allure.attach.file(
                screenshot_path,
                name=f"失败截图_{item.name}",
                attachment_type=allure.attachment_type.PNG
            )
            print(f"\n截图已保存: {screenshot_path}")