# coding=utf-8
"""UU 工具编辑器（TinyMCE）页面元素的定位器。

只放定位表达式，不放任何操作逻辑；带 %s 的是模板，由页面对象填充后使用。
"""
from selenium.webdriver.common.by import By


class UuLocator:
    # ------------------------------------------------------------ 编辑器 iframe / 正文
    EDITOR_IFRAME = (By.ID, "mytextarea_ifr")
    EDITOR_BODY = (By.ID, "tinymce")
    EDITOR_BODY_CHILDREN_XPATH = "//*[@id='tinymce']/*"
    EDITOR_ROOT = (By.CSS_SELECTOR, ".tox-tinymce")

    # ------------------------------------------------------------ 工具栏
    TOOLBAR_SPLIT_TMPL = "div.tox-split-button[aria-label='%s'] span.tox-tbtn"
    TOOLBAR_BUTTON_TMPL = "button.tox-tbtn[aria-label='%s']"
    SELECTBOX_BUTTON_TMPL = "button.tox-tbtn--select[aria-label='%s']"
    KEEP_RATIO_BUTTON = (By.CSS_SELECTOR, ".tox-dialog button[title='保持比例']")

    # ------------------------------------------------------------ 菜单（主文档）
    MENU_BUTTON_XPATH = "//button[contains(@class,'tox-mbtn')][.//span[normalize-space()='%s']]"
    MENU_ITEM_XPATH = ("//div[contains(@class,'tox-collection__item')]"
                       "[.//div[contains(@class,'tox-collection__item-label')]"
                       "[normalize-space()='%s']]")

    # ------------------------------------------------------------ 对话框（主文档）
    DIALOG = (By.CSS_SELECTOR, ".tox-dialog")
    DIALOG_TEXTAREA = (By.CSS_SELECTOR, ".tox-dialog textarea")
    DIALOG_LABEL_XPATH = "//div[contains(@class,'tox-dialog')]//label[normalize-space()='%s']"
    DIALOG_INPUT_BY_ID_XPATH = "//input[@id='%s']"
    DIALOG_FIELD_BY_PLACEHOLDER_CSS = ".tox-dialog input[placeholder='%s']"
    DIALOG_FOOTER_BUTTON_CSS = ".tox-dialog__footer button[title='%s']"
    DIALOG_TAB_XPATH = ("//div[contains(@class,'tox-dialog')]//div[contains(@class,'tox-tab')]"
                        "[normalize-space()='%s']")
    DIALOG_SELECT_BUTTON_XPATH = (".//div[contains(@class,'tox-form__group')]"
                                  "[.//label[normalize-space()='%s']]"
                                  "//button[contains(@class,'tox-listbox')]")

    # ------------------------------------------------------------ 表格
    TABLE_PICKER = (By.CSS_SELECTOR, ".tox-insert-table-picker")
    TABLE_PICKER_CELL_CSS = "div[role='button']"
    TABLE_CELLS_XPATH = "//table/tbody/tr/td"
    TABLE_ROW_CELLS_XPATH = "//table/tbody/tr[%d]/td"
    TABLE_ROW_FIRST_CELL_XPATH = ".//table/tbody/tr[%d]/td[1]"

    # ------------------------------------------------------------ 颜色面板
    COLOR_SWATCH_CSS = ".tox-swatch[title='%s']"

    # ------------------------------------------------------------ 页面底部：复制 / 下载 HTML
    COPY_HTML_BUTTON = (By.CSS_SELECTOR, "button.btn-copy.js-copy")
    DOWNLOAD_HTML_BUTTON = (By.CSS_SELECTOR, "button.btn-export.js-download")
