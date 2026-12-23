# coding=utf-8
"""BasePage：所有页面对象的父类，封装显式等待、元素查找、点击、输入、脚本执行。"""
import time

from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from Common.plugs.get_config import read_config
from Common.plugs.get_log import get_logger

logger = get_logger()


class BasePage:

    def __init__(self, driver):
        self.driver = driver
        self.timeout = int(read_config("driver", "explicit_wait") or 20)

    # ------------------------------------------------------------ 等待
    def wait_present(self, locator, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.presence_of_element_located(locator))

    def wait_visible(self, locator, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.visibility_of_element_located(locator))

    def wait_clickable(self, locator, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.element_to_be_clickable(locator))

    # ------------------------------------------------------------ 查找 / 操作
    def find(self, locator):
        return self.driver.find_element(*locator)

    def find_all(self, locator):
        return self.driver.find_elements(*locator)

    def click(self, locator, timeout=None):
        self.wait_clickable(locator, timeout).click()

    def input_text(self, locator, text, clear=True, timeout=None):
        element = self.wait_present(locator, timeout)
        if clear:
            element.clear()
        element.send_keys(text)
        return element

    def get_text(self, locator, timeout=None):
        return self.wait_visible(locator, timeout).text

    def execute_script(self, script, *args):
        return self.driver.execute_script(script, *args)

    def sleep(self, seconds):
        time.sleep(seconds)

    def press(self, *keys):
        """向当前焦点发送按键，如 press(Keys.CONTROL, 'a')。"""
        for key in keys:
            self.driver.switch_to.active_element.send_keys(key)
