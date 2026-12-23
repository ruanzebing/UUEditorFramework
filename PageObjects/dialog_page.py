# coding=utf-8
"""DialogPage：TinyMCE 对话框的操作封装（插入链接 / 图片 / 查找替换 / 源代码等）。

所有对话框都渲染在主文档里，所以每次操作前先 switch_to.default_content()。
"""
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from Common.plugs.base_page import BasePage
from Locators.uu_locators import UuLocator as loc


class DialogPage(BasePage):

    def _to_main(self):
        self.driver.switch_to.default_content()

    # ------------------------------------------------------------ 输入框
    def field(self, label):
        """按标签文字定位输入框。

        注意：图片对话框【一般】页的【宽度】【高度】是并排放在同一个外层 tox-form__group
        里的两个子分组。若写成 [.//label[text()='高度']]//input，会命中外层分组并取到第一个
        （宽度）输入框。所以这里先取 label，再用它的 for 属性找到真正属于自己的 input。
        """
        self._to_main()
        lbl = WebDriverWait(self.driver, 15).until(EC.presence_of_element_located(
            (By.XPATH, loc.DIALOG_LABEL_XPATH % label)))
        for_id = lbl.get_attribute("for")
        if for_id:
            return self.driver.find_element(By.XPATH, loc.DIALOG_INPUT_BY_ID_XPATH % for_id)
        return lbl.find_element(By.XPATH, "following-sibling::input[1]")

    def input(self, label, value):
        """按标签填写输入框；填完按 TAB 失焦，触发 change 把值提交给对话框。"""
        field = self.field(label)
        field.clear()
        field.send_keys(value)
        field.send_keys(Keys.TAB)
        time.sleep(0.3)

    def input_by_placeholder(self, placeholder, value):
        """按 placeholder 填写输入框（查找替换对话框没有 label，只有 placeholder）。"""
        self._to_main()
        field = WebDriverWait(self.driver, 15).until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, loc.DIALOG_FIELD_BY_PLACEHOLDER_CSS % placeholder)))
        field.clear()
        field.send_keys(value)
        time.sleep(0.2)

    # ------------------------------------------------------------ 按钮 / 标签页 / 下拉
    def button(self, title):
        """点击对话框底部按钮（保存 / 取消 / 寻找 / 替换全部 ...）。"""
        self._to_main()
        WebDriverWait(self.driver, 15).until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, loc.DIALOG_FOOTER_BUTTON_CSS % title))).click()
        time.sleep(0.8)

    def tab(self, name):
        """切换对话框标签页，例如【一般】/【高级】。"""
        self._to_main()
        WebDriverWait(self.driver, 15).until(EC.element_to_be_clickable(
            (By.XPATH, loc.DIALOG_TAB_XPATH % name))).click()
        time.sleep(0.6)

    def select(self, label, value):
        """操作对话框内的下拉框，例如图片【高级】页的【边框样式】。"""
        self._to_main()
        dialog = self.driver.find_element(*loc.DIALOG)
        dialog.find_element(By.XPATH, loc.DIALOG_SELECT_BUTTON_XPATH % label).click()
        time.sleep(0.5)
        WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(
            (By.XPATH, loc.MENU_ITEM_XPATH % value))).click()
        time.sleep(0.3)

    def keep_ratio(self):
        """点击【保持比例】锁形按钮，解除宽高比例锁定。"""
        self._to_main()
        self.driver.find_element(*loc.KEEP_RATIO_BUTTON).click()
        time.sleep(0.3)

    # ------------------------------------------------------------ 状态读取
    def is_open(self):
        self._to_main()
        return bool(self.driver.find_elements(*loc.DIALOG))

    def source_text(self):
        """读取【源代码】对话框 textarea 中的内容。"""
        self._to_main()
        return self.driver.find_element(*loc.DIALOG_TEXTAREA).get_property("value")
