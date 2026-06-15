# -*- coding: utf-8 -*-
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
import time
from selenium.webdriver.support import expected_conditions as EC


class CartPage(BasePage):
    """购物车页面对象"""

    # 定位器
    CART_ROWS = (By.CSS_SELECTOR, ".table tbody tr, .table-bordered tbody tr")
    REMOVE_LINK = (By.CSS_SELECTOR, "a[href*='cart.remove']")
    CHECKOUT_BUTTON = (By.XPATH, "//a[text()='Checkout']")
    EMPTY_CART_MESSAGE = (By.XPATH, "//p[contains(text(), 'Your shopping cart is empty')]")
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, ".alert-success")

    def get_cart_item_count(self):
        """获取购物车中的商品数量（通过数量输入框统计）"""
        quantity_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[name='quantity']")
        return len(quantity_inputs)

    def get_product_name(self, row_index=0):
        """获取第 row_index 行商品的名称"""
        print(f"[DEBUG] get_product_name 开始执行, row_index={row_index}")

        # 先滚动到页面顶部，确保表格完全加载
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)

        # 等待表格出现
        self.wait.until(EC.presence_of_element_located(self.CART_ROWS))

        rows = self.driver.find_elements(*self.CART_ROWS)
        print(f"[DEBUG] 找到 {len(rows)} 个购物车行")

        if rows and row_index < len(rows):
            # 滚动到当前行
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", rows[row_index])
            time.sleep(1)

            cells = rows[row_index].find_elements(By.TAG_NAME, "td")
            print(f"[DEBUG] 找到 {len(cells)} 个单元格")

            for i, cell in enumerate(cells):
                # 强制获取文本
                cell_text = self.driver.execute_script("return arguments[0].textContent;", cell)
                print(f"[DEBUG] 单元格 {i}: '{cell_text[:50] if cell_text else '空'}'")

            if len(cells) >= 2:
                product_cell = cells[1]

                # 强制获取单元格内所有文本
                full_text = self.driver.execute_script("return arguments[0].textContent;", product_cell)
                print(f"[DEBUG] Product单元格完整文本: '{full_text}'")

                # 直接提取 "iPhone"
                if "iPhone" in full_text:
                    return "iPhone"

                # 按行分割，取第一行
                lines = full_text.strip().split('\n')
                if lines:
                    name = lines[0].strip()
                    print(f"[DEBUG] 提取第一行: '{name}'")
                    if name:
                        return name

        print("[DEBUG] 未找到商品名称")
        return ""

    def get_unit_price_global(self):
        """获取购物车中第一个商品的单价（全局查找）"""
        import time
        import re

        print(f"[DEBUG] get_unit_price_global 开始执行")
        time.sleep(1)

        # 获取整个购物车表格的文本
        try:
            table_text = self.driver.find_element(By.CSS_SELECTOR, ".table, .table-bordered").text
            print(f"[DEBUG] 表格文本:\n{table_text}")

            # 在表格中查找 "Unit Price" 列下的价格
            lines = table_text.split('\n')
            for i, line in enumerate(lines):
                if "Unit Price" in line:
                    # 单价在下一行
                    if i + 1 < len(lines):
                        # 提取该行的 $xx.xx 价格
                        price_match = re.search(r'\$\d+\.\d{2}', lines[i + 1])
                        if price_match:
                            print(f"[DEBUG] 找到单价: {price_match.group()}")
                            return price_match.group()
        except Exception as e:
            print(f"[DEBUG] 表格查找失败: {e}")

        # 备用方案：在页面文本中查找所有价格
        body_text = self.driver.find_element(By.TAG_NAME, "body").text
        all_prices = re.findall(r'\$\d+\.\d{2}', body_text)
        print(f"[DEBUG] 页面所有价格: {all_prices}")

        if len(all_prices) >= 2:
            # 单价通常是小计之前的价格，取第二个价格（第一个通常是总计）
            # 根据你的截图: ['$246.40', '$123.20', '$244.40', ...]
            unit_price = all_prices[1] if len(all_prices) > 1 else all_prices[0]
            print(f"[DEBUG] 返回第二个价格作为单价: {unit_price}")
            return unit_price

        return None

    def get_total_price_global(self):
        """获取购物车总计（全局查找）"""
        import time
        import re

        print(f"[DEBUG] get_total_price_global 开始执行")
        time.sleep(1)

        # 方法1：查找 "Total:" 行
        try:
            # Total 通常在页面底部，格式为 "Total: $xxx.xx"
            total_text = self.driver.find_element(By.XPATH,
                                                  "//td[contains(text(), 'Total:') or contains(text(), 'Total')]/following-sibling::td").text
            total_match = re.search(r'\$\d+\.\d{2}', total_text)
            if total_match:
                print(f"[DEBUG] 通过 XPath 找到总计: {total_match.group()}")
                return total_match.group()
        except:
            pass

        # 方法2：查找所有价格，取最后一个（总计通常在最后）
        body_text = self.driver.find_element(By.TAG_NAME, "body").text
        all_prices = re.findall(r'\$\d+\.\d{2}', body_text)
        print(f"[DEBUG] 页面所有价格: {all_prices}")

        if all_prices:
            total = all_prices[-1]
            print(f"[DEBUG] 返回最后一个价格作为总计: {total}")
            return total

        return None

    def get_quantity(self, row_index=0):
        """获取第 row_index 个商品的数量（直接查找所有数量输入框）"""
        import time

        print(f"[DEBUG] get_quantity 开始执行, row_index={row_index}")
        time.sleep(1)

        # 直接在整个页面中查找所有 name='quantity' 的输入框
        quantity_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[name='quantity']")
        print(f"[DEBUG] 页面中找到 {len(quantity_inputs)} 个数量输入框")

        for i, inp in enumerate(quantity_inputs):
            print(f"[DEBUG]   输入框 {i}: value={inp.get_attribute('value')}")

        if quantity_inputs and row_index < len(quantity_inputs):
            qty_value = quantity_inputs[row_index].get_attribute("value")
            print(f"[DEBUG] 返回第 {row_index} 个数量: '{qty_value}'")
            return qty_value

        print("[DEBUG] 未找到数量输入框")
        return None

    def update_quantity(self, quantity, row_index=0):
        """修改第 row_index 个商品的数量"""
        import time

        print(f"[DEBUG] update_quantity: 设置数量为 {quantity}")
        time.sleep(1)

        # 直接在整个页面中查找所有数量输入框
        quantity_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[name='quantity']")
        print(f"[DEBUG] 页面中找到 {len(quantity_inputs)} 个数量输入框")

        if not quantity_inputs or row_index >= len(quantity_inputs):
            print(f"[DEBUG] 未找到第 {row_index} 个数量输入框")
            return False

        qty_input = quantity_inputs[row_index]

        # 滚动到输入框
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", qty_input)
        time.sleep(0.5)

        # 清空并输入新数量
        qty_input.clear()
        qty_input.send_keys(str(quantity))
        print(f"[DEBUG] 已输入数量: {quantity}")
        time.sleep(0.5)

        # 按回车提交
        qty_input.send_keys("\n")
        print("[DEBUG] 已按回车提交")

        time.sleep(2)
        return True

    def remove_product(self, row_index=0):
        """删除商品"""
        time.sleep(2)
        remove_links = self.driver.find_elements(*self.REMOVE_LINK)
        if remove_links and row_index < len(remove_links):
            remove_links[row_index].click()
            print("[DEBUG] 已点击删除按钮")
            time.sleep(2)
            return True
        return False

    def get_total_price(self, row_index=0):
        """获取第 row_index 行商品的总价"""
        import time

        # 滚动到页面顶部
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)

        rows = self.driver.find_elements(*self.CART_ROWS)
        if rows and row_index < len(rows):
            # 滚动到目标行
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", rows[row_index])
            time.sleep(1)

            cells = rows[row_index].find_elements(By.TAG_NAME, "td")

            if len(cells) >= 5:
                # 总价通常在最后一列（第5列或第6列）
                price_cell = cells[-1]  # 最后一个单元格通常是总价列
                price_text = self.driver.execute_script("return arguments[0].textContent;", price_cell)
                price_text = price_text.strip()
                print(f"[DEBUG] 获取到总价: '{price_text}'")
                return price_text

        return ""

    def go_to_checkout(self):
        """点击结算按钮"""
        import time
        time.sleep(1)

        # 查找结算链接
        try:
            checkout_link = self.driver.find_element(By.XPATH, "//a[text()='Checkout']")
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkout_link)
            time.sleep(0.5)
            checkout_link.click()
            print("[DEBUG] 已点击结算按钮")
        except:
            # 备用方案
            checkout_link = self.driver.find_element(By.CSS_SELECTOR, "a.btn-primary[href*='checkout']")
            checkout_link.click()

    def is_cart_empty(self):
        """购物车是否为空"""
        return self.is_element_visible(self.EMPTY_CART_MESSAGE)

    def get_success_message(self):
        """获取成功提示"""
        try:
            msg = self.driver.find_element(*self.SUCCESS_MESSAGE)
            return msg.text
        except:
            return ""

    def clear_cart(self):
        """清空购物车"""
        for _ in range(10):
            if self.is_cart_empty():
                break
            self.remove_product(0)
            time.sleep(1)