# coding=utf-8
"""EditorPage：UU 工具编辑器（TinyMCE）页面对象。

把「正文输入、格式设置、工具栏、菜单、表格、取正文」等业务操作封装在这里；
定位表达式全部来自 Locators.uu_locators.UuLocator，用例里不出现任何 By / XPath。
"""
import time

from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from Common.plugs.base_page import BasePage
from Locators.uu_locators import UuLocator as loc
from PageObjects.dialog_page import DialogPage


class EditorPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver)
        self.dialog = DialogPage(driver)

    # ============================================================ iframe 切换
    def to_main(self):
        """切回主文档（菜单栏 / 工具栏 / 对话框都在主文档中）。"""
        self.driver.switch_to.default_content()

    def to_editor(self, timeout=20):
        """从任意位置切回正文 iframe，返回可输入 / 可按键的 body 元素。"""
        self.driver.switch_to.default_content()
        WebDriverWait(self.driver, timeout).until(
            EC.frame_to_be_available_and_switch_to_it(loc.EDITOR_IFRAME))
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(loc.EDITOR_BODY))

    # ============================================================ 正文输入
    def clean(self):
        """清空正文。

        网站会把编辑内容实时保存在浏览器本地，为避免上一条用例的内容残留，
        每条用例开始前先全选并删除。
        """
        body = self.to_editor()
        body.click()
        body.send_keys(Keys.CONTROL, "a")
        body.send_keys(Keys.DELETE)
        time.sleep(0.3)

    def type_lines(self, lines):
        """在正文区逐行输入内容，行与行之间按 Enter 分段。"""
        body = self.to_editor()
        body.click()
        for index, line in enumerate(lines):
            if index > 0:
                body.send_keys(Keys.ENTER)
            body.send_keys(line)
        time.sleep(0.3)
        return body

    def select_line(self, index):
        """选中正文第 index 行（从 0 开始）的全部内容。

        使用真实键盘事件（Home + Shift+End），保证 TinyMCE 内部选区同步。
        正文区的直接子元素即"行"：普通段落为 p，设置标题后变成 h1~h6，
        转成列表后变成 ol / ul，所以统一取 body 的直接子元素。
        """
        body = self.to_editor()
        WebDriverWait(self.driver, 20).until(
            lambda d: d.find_elements(By.XPATH, loc.EDITOR_BODY_CHILDREN_XPATH)
            if len(d.find_elements(By.XPATH, loc.EDITOR_BODY_CHILDREN_XPATH)) > index else False)
        paragraphs = self.driver.find_elements(By.XPATH, loc.EDITOR_BODY_CHILDREN_XPATH)
        paragraphs[index].click()
        time.sleep(0.2)
        body.send_keys(Keys.HOME)
        ActionChains(self.driver).key_down(Keys.SHIFT).send_keys(Keys.END) \
            .key_up(Keys.SHIFT).perform()
        time.sleep(0.2)

    def select_all(self):
        """选中正文区全部内容（Ctrl+A）。

        这里不点击任何元素、直接发 Ctrl+A：插入表格后正文中心会被表格的列 / 行
        调整手柄遮挡，点击元素中心会报 ElementClickInterceptedException。
        """
        self.to_editor()
        ActionChains(self.driver).key_down(Keys.CONTROL).send_keys("a") \
            .key_up(Keys.CONTROL).perform()
        time.sleep(0.2)

    def deselect(self):
        """截图前取消文字选中状态。

        设置格式 / 颜色后文字仍处于选中状态，浏览器会用蓝色高亮块盖住文字，
        截图上看不到真实效果。点正文最后一行的行尾空白处让光标落下即可；
        对话框打开时鼠标会点到对话框上，这时改用 JS 清除选区。
        """
        self.to_main()
        dialog_open = bool(self.driver.find_elements(*loc.DIALOG))
        body = self.to_editor()
        if not dialog_open:
            blocks = body.find_elements(By.XPATH, "./*")
            target = blocks[-1] if blocks else body
            size = target.size
            try:
                ActionChains(self.driver).move_to_element_with_offset(
                    target, max(size["width"] - 8, 1),
                    max(size["height"] // 2, 1)).click().perform()
            except Exception:
                pass
            time.sleep(0.3)
        # 兜底：确保选区一定被清掉（点击被拦截 / 编辑区失焦时仍然有效）
        self.driver.execute_script(
            "var s = window.getSelection(); if (s) s.removeAllRanges();")
        time.sleep(0.3)

    # ============================================================ 工具栏
    def toolbar(self, label):
        """点击工具栏按钮。普通按钮和【有序列表 / 无序列表】这类带下拉箭头的
        分段按钮（tox-split-button）都能处理。

        label 取值示例：粗体 / 斜体 / 下划线 / 删除线 / 有序列表 / 无序列表 / 居中对齐
        """
        self.to_main()
        splits = self.driver.find_elements(
            By.CSS_SELECTOR, loc.TOOLBAR_SPLIT_TMPL % label)
        if splits:
            splits[0].click()
        else:
            self.driver.find_element(
                By.CSS_SELECTOR, loc.TOOLBAR_BUTTON_TMPL % label).click()
        time.sleep(0.3)

    def selectbox(self, aria_label, value):
        """操作工具栏下拉框：字体 / 字体大小 / 样式（段落）。

        aria_label: 字体 | 字体大小 | 样式
        value:      如 Arial Black | 18pt | 一级标题
        """
        self.to_main()
        self.driver.find_element(
            By.CSS_SELECTOR, loc.SELECTBOX_BUTTON_TMPL % aria_label).click()
        time.sleep(0.5)
        WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(
            (By.XPATH, self.menu_item_xpath(value)))).click()
        time.sleep(0.3)

    def click_color(self, name):
        """在【文本颜色】面板里点击指定颜色的色块，例如「红色」。"""
        self.to_main()
        WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, loc.COLOR_SWATCH_CSS % name))).click()
        time.sleep(0.8)

    # ============================================================ 菜单
    @staticmethod
    def menu_item_xpath(name):
        return loc.MENU_ITEM_XPATH % name

    def click_menu(self, menu_name, item_name):
        """点击一级菜单并点击其中的菜单项，例如 插入 -> 链接..."""
        self.to_main()
        self.driver.find_element(
            By.XPATH, loc.MENU_BUTTON_XPATH % menu_name).click()
        time.sleep(0.6)
        WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(
            (By.XPATH, self.menu_item_xpath(item_name)))).click()
        time.sleep(0.8)

    def hover_menu(self, menu_name, item_name):
        """点击一级菜单并把鼠标悬浮到菜单项上（用于展开二级菜单 / 颜色面板 / 表格网格）。"""
        self.to_main()
        self.driver.find_element(
            By.XPATH, loc.MENU_BUTTON_XPATH % menu_name).click()
        time.sleep(0.6)
        item = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located(
            (By.XPATH, self.menu_item_xpath(item_name))))
        ActionChains(self.driver).move_to_element(item).perform()
        time.sleep(0.8)
        return item

    # ============================================================ 表格
    def insert_table(self, rows, cols):
        """在【表格】菜单的网格选择器中选择 rows 行 cols 列并插入表格。"""
        self.hover_menu("表格", "表格")
        picker = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(loc.TABLE_PICKER))
        cells = picker.find_elements(By.CSS_SELECTOR, loc.TABLE_PICKER_CELL_CSS)
        columns = 0
        first_top = cells[0].location["y"]
        for cell in cells:
            if cell.location["y"] != first_top:
                break
            columns += 1
        target = cells[(rows - 1) * columns + (cols - 1)]
        ActionChains(self.driver).move_to_element(target).click().perform()
        time.sleep(0.8)

    def context_menu(self, element, *path):
        """在元素上右键，并依次点击 / 悬浮右键菜单项，如 单元格 -> 合并单元格。

        右键发生在正文 iframe 内，但 TinyMCE 的菜单 UI 渲染在主文档中，
        因此右键之后必须先切回主文档才能定位菜单项。
        """
        ActionChains(self.driver).context_click(element).perform()
        time.sleep(1.0)
        self.to_main()
        for index, name in enumerate(path):
            item = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located(
                (By.XPATH, self.menu_item_xpath(name))))
            ActionChains(self.driver).move_to_element(item).perform()
            time.sleep(0.6)
            if index == len(path) - 1:
                item.click()
        time.sleep(0.5)

    def click_cell(self, cell):
        """点击单元格。

        表格插入后，TinyMCE 会在正文里叠加列 / 行调整手柄（ephox-snooker-resizer-bar），
        它们恰好盖在单元格中心线上，直接 click() 会报 ElementClickInterceptedException。
        这里先让这些手柄不接收鼠标事件，再正常点击单元格。
        """
        self.to_editor()
        self.driver.execute_script(
            "var bars = document.querySelectorAll('.ephox-snooker-resizer-bar');"
            "for (var i = 0; i < bars.length; i++) { bars[i].style.pointerEvents = 'none'; }")
        cell.click()

    def select_cells(self, cells, cols, rows):
        """选中表格中一块矩形区域的单元格：先点第一个单元格，
        再用 Shift + 右方向键向右扩展、Shift + 下方向键向下扩展。

        这是 TinyMCE 认可的"单元格选中"方式（会给 td 加上 data-mce-selected，
        【合并单元格】【对齐】等命令才可用）；鼠标拖拽和 Ctrl+A 都无效。
        """
        self.to_editor()
        self.click_cell(cells[0])
        time.sleep(0.3)
        for _ in range(cols - 1):
            ActionChains(self.driver).key_down(Keys.SHIFT).send_keys(Keys.ARROW_RIGHT) \
                .key_up(Keys.SHIFT).perform()
            time.sleep(0.15)
        for _ in range(rows - 1):
            ActionChains(self.driver).key_down(Keys.SHIFT).send_keys(Keys.ARROW_DOWN) \
                .key_up(Keys.SHIFT).perform()
            time.sleep(0.15)
        time.sleep(0.2)

    def fill_table_row(self, row_index, values):
        """在表格第 row_index 行（从 1 开始）依次按 Tab 输入各列内容。"""
        body = self.to_editor()
        first = body.find_element(
            By.XPATH, loc.TABLE_ROW_FIRST_CELL_XPATH % row_index)
        self.click_cell(first)
        for index, value in enumerate(values):
            if index > 0:
                body.send_keys(Keys.TAB)
            body.send_keys(value)
        time.sleep(0.3)

    def table_cells(self):
        """返回当前正文中表格的全部单元格。"""
        self.to_editor()
        return self.driver.find_elements(By.XPATH, loc.TABLE_CELLS_XPATH)

    def table_row_cells(self, row_index):
        """返回表格第 row_index 行（从 1 开始）的全部单元格。"""
        self.to_editor()
        return self.driver.find_elements(By.XPATH, loc.TABLE_ROW_CELLS_XPATH % row_index)

    # ============================================================ 取正文 / 页面底部按钮
    def content(self):
        """取编辑器正文的 HTML，供断言使用。

        优先用 TinyMCE 官方 API（tinymce.activeEditor.getContent()），
        取不到时直接读正文 iframe 的 innerHTML，保证断言不会因为取不到内容而误判。
        """
        self.to_main()
        html = self.driver.execute_script(
            "try { return tinymce.activeEditor.getContent(); } catch (e) { return ''; }")
        if not html:
            html = self.driver.execute_script(
                "var f = document.getElementById('%s');"
                "return f && f.contentDocument.getElementById('%s')"
                " ? f.contentDocument.getElementById('%s').innerHTML : '';"
                % (loc.EDITOR_IFRAME[1], loc.EDITOR_BODY[1], loc.EDITOR_BODY[1]))
        return html or ""

    def copy_html(self):
        """点击页面底部的【复制 HTML】按钮。"""
        self.to_main()
        self.driver.find_element(*loc.COPY_HTML_BUTTON).click()
        time.sleep(0.8)

    def download_html(self):
        """点击页面底部的【下载 HTML】按钮。"""
        self.to_main()
        self.driver.find_element(*loc.DOWNLOAD_HTML_BUTTON).click()
        time.sleep(1.5)

    def scroll_into_view(self):
        """把整个编辑器滚动到视口顶部，保证截图能完整拍到编辑区。"""
        self.to_main()
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'start'});",
            self.driver.find_element(*loc.EDITOR_ROOT))
        time.sleep(0.8)
