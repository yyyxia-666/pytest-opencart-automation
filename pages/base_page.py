# -*- coding: utf-8 -*-
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
import logging

logger = logging.getLogger(__name__)


class BasePage:
    """所有页面类的基类，封装通用方法"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def click(self, locator):
        """点击元素 - 先滚动到可见位置再点击"""
        element = self.wait.until(EC.presence_of_element_located(locator))
        # 滚动到元素位置
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        # 等待元素可点击
        self.wait.until(EC.element_to_be_clickable(locator))
        # 使用 ActionChains 点击，避免被遮挡
        ActionChains(self.driver).move_to_element(element).click().perform()
        logger.info(f"点击元素: {locator}")

    def input_text(self, locator, text):
        """输入文本"""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)
        logger.info(f"输入文本: {text} 到元素 {locator}")

    def get_text(self, locator):
        """获取元素文本"""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        return element.text

    def is_element_visible(self, locator):
        """判断元素是否可见"""
        try:
            self.wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def get_current_url(self):
        """获取当前URL"""
        return self.driver.current_url

    def take_screenshot(self, name="screenshot"):
        """截图"""
        self.driver.save_screenshot(f"reports/screenshots/{name}.png")
        logger.info(f"截图已保存: {name}")

    def scroll_to_element(self, locator):
        """滚动到元素位置"""
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        return element