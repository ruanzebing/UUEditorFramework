# UUEditorFramework

UU 工具编辑器（TinyMCE 富文本编辑器，https://uutool.cn/tinymce/ ）的 UI 自动化测试框架。

由赛题单文件脚本 `test_Uutool222.py` 重构而来，保留 R001 ~ R011 共 11 个需求、16 条用例的全部操作步骤与断言，按 **用例 / 页面对象 / 定位 / 数据 / 公共支撑** 五层组织。

技术栈：Python 3.12 + Selenium 4.49 + pytest 9（PageObject 模式）。

---

## 一、目录结构

```
UUEditorFramework/
├── Cases/                     用例层
│   ├── __init__.py
│   ├── conftest.py            夹具 + 失败自动截图钩子
│   └── test_uu_editor.py      16 条测试用例
├── PageObjects/               页面对象层
│   ├── __init__.py
│   ├── editor_page.py         EditorPage：编辑器页面业务操作
│   └── dialog_page.py         DialogPage：TinyMCE 对话框操作
├── Locators/                  定位层
│   ├── __init__.py
│   └── uu_locators.py         UuLocator：全部定位表达式
├── TestDatas/                 数据层
│   ├── __init__.py
│   └── uu_datas.py            URL 与 R001~R011 测试数据
├── Common/                    公共支撑层
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── config.ini         配置文件
│   └── plugs/
│       ├── __init__.py
│       ├── base_page.py       BasePage：WebDriver 基础封装
│       ├── driver_factory.py  浏览器工厂
│       ├── get_config.py      读配置
│       ├── get_log.py         日志
│       └── screenshot.py      失败截图
├── OutPuts/                   运行产物（不提交）
│   ├── log/                   按天日志 YYYY-MM-DD.log
│   ├── screenshots/           失败截图 {case_id}_FAILED.png
│   └── reports/               预留
├── pytest.ini                 pytest 配置
├── requirements.txt           Python 依赖
├── run.py                     执行入口
├── .gitignore                 忽略 IDE / 虚拟环境 / 缓存 / 运行产物
└── README.md                  本文档
```

依赖方向（单向）：`Cases → PageObjects → Locators`，`PageObjects → Common/plugs/BasePage`，`Cases / PageObjects → TestDatas`。用例与页面对象中不出现任何 `By`、XPath 等定位字符串。

---

## 二、各文件内容说明

### 1. `Cases/test_uu_editor.py` —— 测试用例

`class TestUutool`，“一个需求一组用例”，共 16 条：

| 用例方法 | 对应需求 | 条数 | 操作要点 | 断言要点 |
|---|---|---|---|---|
| `test_Uutool_R001` | 段落格式：一级标题 + 二级标题 + 预览 | 4 | 输入两行 → 分别设一级/二级标题 → 查看-预览 | `content` 含 `<h1>` 且含第 1 行、含 `<h2>` 且含第 2 行 |
| `test_Uutool_R002` | 粗体 / 斜体 / 下划线 / 删除线叠加 | 2 | 输入 → 全选 → 依次点四个工具按钮 | 含 `<strong>`、`<em>`、`underline`、`line-through` |
| `test_Uutool_R003` | 有序列表 + 无序列表 | 2 | 两行分别转有序 / 无序列表 | 含 `<ol>` + 第 1 行、`<ul>` + 第 2 行 |
| `test_Uutool_R004` | 字体 Arial Black + 字号 18pt | 1 | 全选 → 设字体 → 全选 → 设字号 | 含 `arial black`、`18pt` |
| `test_Uutool_R005` | 插入链接 | 1 | 全选 → 插入-链接 → 地址填 URL → 保存 | 含 `href="URL"`、`>慕测平台<` |
| `test_Uutool_R006` | 3 行 4 列表格 + 合并第一行 + 居中 | 1 | 插入表格 → 全表居中 → 选中首行 → 右键合并单元格 → 填 3 行内容 | 3 个 `<tr>`、`colspan="4"`、`text-align:center`、各单元格文字齐全 |
| `test_Uutool_R007` | 插入图片（一般页 + 高级页） | 1 | 填源 / 替代描述 → 解除保持比例 → 宽高 200 → 高级页填间距、边框、线型 | 宽高 200、alt、`border-width:2px`、`border-style:solid`、`margin:10px` |
| `test_Uutool_R008` | 代码格式 + 源代码视图 | 1 | 全选 → 格式-代码 → 查看-源代码 | 源代码框内 `<code>` 且含正文 |
| `test_Uutool_R009` | 复制 HTML + 下载 HTML | 1 | 输入 → 点页面底部复制、下载按钮 | 正文仍包含输入文字（按钮点击未抛异常） |
| `test_Uutool_R010` | 查找并替换 | 1 | 编辑-查找并替换 → 寻找“测试”→ 替换为“比赛”→“寻找”→“替换全部” | 正文等于预期替换结果，且不再含“测试” |
| `test_Uutool_R011` | 文本颜色——红色 | 1 | 全选 → 格式-文本颜色 → 选红色 | 含 `#e03e2d` 且正文不变 |

说明：
- 参数化统一用 `@pytest.mark.parametrize("case", D.xxx_CASES, ids=[c["case_id"] ...])`，`case` 数据来自 `TestDatas/uu_datas.py`，用例节点 ID 保持 `Uutool_R001_001` 这类原始编号。
- 每条用例开始都调用 `editor.clean()` 清空正文（网站会把内容保存在浏览器本地，避免上一条用例残留）。
- **用例通过后不截图**；截图只在失败时由 `conftest.py` 钩子自动保存。

### 2. `Cases/conftest.py` —— 夹具与钩子

| 成员 | 作用 |
|---|---|
| `driver` fixture（function 级） | 调 `create_driver()` 启动 Chrome → `driver.get(config.ini 的 base_url)` → `yield` → 结束后 `quit()`；每条用例独立浏览器 |
| `editor` fixture | 返回 `EditorPage(driver)` |
| `dialog` fixture | 返回 `DialogPage(driver)` |
| `_get_case_id(item)` | 从参数化 `case["case_id"]` 取用例 ID，没有则用用例名 |
| `pytest_runtest_makereport(item, call)` | hookwrapper：仅当 `report.when == "call"` 且失败时，调 `save_failure_shot()` 保存 `{case_id}_FAILED.png`，写日志，并把路径追加到报告「失败自动截图」小节（替代原 `_auto_shot_on_failure` 装饰器） |

### 3. `PageObjects/editor_page.py` —— EditorPage（编辑器业务操作）

继承 `BasePage`，持有 `self.dialog = DialogPage(driver)`。方法按类分组：

- **iframe 切换**：`to_main()` 回主文档；`to_editor(timeout=20)` 切进 `mytextarea_ifr` 并返回 `#tinymce` body。
- **正文输入**：`clean()` 全选删除；`type_lines(lines)` 逐行输入（行间 Enter）；`select_line(index)` 选中第 index 行（Home + Shift+End）；`select_all()` 发 Ctrl+A（不点击元素，避免被表格手柄遮挡）；`deselect()` 截图前清除选区（点末行行尾空白，对话框打开时改用 JS `removeAllRanges`）。
- **工具栏**：`toolbar(label)` 点击按钮，兼容普通按钮与 `tox-split-button`（如有序/无序列表）；`selectbox(aria_label, value)` 操作字体/字体大小/样式下拉框；`click_color(name)` 点颜色面板的色块（如红色）。
- **菜单**：`menu_item_xpath(name)`、`click_menu(menu, item)` 点一级菜单再点菜单项，`hover_menu(menu, item)` 点菜单并悬浮菜单项（用于展开二级菜单/颜色面板/表格网格）。
- **表格**：`insert_table(rows, cols)` 按网格位置选行列插入；`context_menu(element, *path)` 右键后逐级悬浮并点击菜单（如 单元格→合并单元格）；`click_cell(cell)` 先禁用 `ephox-snooker-resizer-bar` 手柄的鼠标事件再点击；`select_cells(cells, cols, rows)` 点首格后 Shift+方向键矩形选区；`fill_table_row(row_index, values)` 点首格后按 Tab 逐格输入；`table_cells()` / `table_row_cells(row_index)` 取单元格。
- **结果读取与页面按钮**：`content()` 优先 `tinymce.activeEditor.getContent()`，失败时回退读 iframe 内 `innerHTML`；`copy_html()` / `download_html()` 点页面底部两个按钮；`scroll_into_view()` 把编辑器滚到视口顶部后截图。

### 4. `PageObjects/dialog_page.py` —— DialogPage（对话框操作）

所有对话框在主文档中，每个方法先 `_to_main()` 再操作：

| 方法 | 作用 |
|---|---|
| `field(label)` | 按 `label` 文字定位输入框：先取 `label` 的 `for` 再找对应 `input`（避免宽/高两个子分组被外层 group 误命中） |
| `input(label, value)` | 清空 + 输入 + 按 TAB 失焦提交 change |
| `input_by_placeholder(placeholder, value)` | 查找替换对话框按 placeholder 填值 |
| `button(title)` | 点底部按钮（保存 / 取消 / 寻找 / 替换全部…） |
| `tab(name)` | 切换标签页（一般 / 高级） |
| `select(label, value)` | 操作对话框下拉框（如边框样式=实线） |
| `keep_ratio()` | 点「保持比例」锁形按钮解除宽高锁定 |
| `is_open()` | 当前是否有 `.tox-dialog` |
| `source_text()` | 读源代码对话框 `textarea` 的值 |

### 5. `Locators/uu_locators.py` —— UuLocator（定位表达式）

纯常量类，不含逻辑，按区域分组：

- 编辑器：`EDITOR_IFRAME`、`EDITOR_BODY`、`EDITOR_BODY_CHILDREN_XPATH`、`EDITOR_ROOT`
- 工具栏：`TOOLBAR_SPLIT_TMPL`、`TOOLBAR_BUTTON_TMPL`、`SELECTBOX_BUTTON_TMPL`、`KEEP_RATIO_BUTTON`
- 菜单：`MENU_BUTTON_XPATH`、`MENU_ITEM_XPATH`
- 对话框：`DIALOG`、`DIALOG_TEXTAREA`、`DIALOG_LABEL_XPATH`、`DIALOG_INPUT_BY_ID_XPATH`、`DIALOG_FIELD_BY_PLACEHOLDER_CSS`、`DIALOG_FOOTER_BUTTON_CSS`、`DIALOG_TAB_XPATH`、`DIALOG_SELECT_BUTTON_XPATH`
- 表格：`TABLE_PICKER`、`TABLE_PICKER_CELL_CSS`、`TABLE_CELLS_XPATH`、`TABLE_ROW_CELLS_XPATH`、`TABLE_ROW_FIRST_CELL_XPATH`
- 颜色：`COLOR_SWATCH_CSS`
- 页面底部：`COPY_HTML_BUTTON`、`DOWNLOAD_HTML_BUTTON`

带 `%s` 的是模板，由页面对象填充后传入 `find_element/find_elements`。

### 6. `TestDatas/uu_datas.py` —— 测试数据

| 变量 | 内容 |
|---|---|
| `BASE_URL` | `https://uutool.cn/tinymce/` |
| `R001_CASES` | 4 组 `{case_id, line1, line2}` |
| `R002_CASES` | 2 组 `{case_id, text}` |
| `R003_CASES` | 2 组 `{case_id, line1, line2}` |
| `R004_CASES` | 1 组 `{case_id, text}` |
| `R005_DATA` | `{case_id, text, url}` |
| `R006_DATA` | `{case_id, rows, cols, row1, row2, row3, expected_cells}` |
| `R007_DATA` | `{case_id, src, alt, width, height, vspace, hspace, border_width, border_style}` |
| `R008_DATA` | `{case_id, text}` |
| `R009_DATA` | `{case_id, text}` |
| `R010_DATA` | `{case_id, text, find, replace, expected}` |
| `R011_DATA` | `{case_id, text, color_name, color_value}` |

### 7. `Common/plugs/` —— 公共能力

- `base_page.py`：`BasePage` 基类，方法 `wait_present`、`wait_visible`、`wait_clickable`、`find`、`find_all`、`click`、`input_text`、`get_text`、`execute_script`、`sleep`、`press`；显式等待超时读 `config.ini` 的 `explicit_wait`。
- `driver_factory.py`：`create_driver(headless=False)` —— 加 `--disable-blink-features=AutomationControlled` 选项；`chrome_driver` 路径存在则用 `Service(executable_path=...)`，否则交给 Selenium Manager；最大化窗口并按 `implicit_wait` 设置隐式等待。
- `get_config.py`：`BASE_DIR`（向上三层到项目根）、`CONFIG_FILE`、`read_config(field, key)` —— `configparser` 读取并把 `base_dir` 占位替换为项目根目录、`/` 转当前系统分隔符。
- `get_log.py`：`Log.get_logger()`（`get_logger()` 包装），输出 `%(asctime)s - %(name)s - %(levelname)s - %(message)s` 到控制台（INFO 以上）和 `OutPuts/log/YYYY-MM-DD.log`（DEBUG 以上），进程内只初始化一次。
- `screenshot.py`：`get_screenshot_dir()` 返回并创建 `screenshot_path`；`save_failure_shot(driver, name)` 保存 `{name}_FAILED.png`，异常时返回原因文字不抛出。

### 8. `Common/config/config.ini`

```ini
[path]
log_path = base_dir/OutPuts/log/
screenshot_path = base_dir/OutPuts/screenshots/
report_path = base_dir/OutPuts/reports/

[driver]
chrome_driver = C:\Program Files\Google\Chrome\Application\chromedriver.exe
implicit_wait = 10
explicit_wait = 20

[env]
base_url = https://uutool.cn/tinymce/
```

`base_dir/` 由 `get_config.py` 在读取时替换为绝对路径，所以从任意目录执行都能找到输出目录。换机器只改 `chrome_driver`。

### 9. 根目录文件

- `pytest.ini`：`testpaths = Cases`、文件/类/函数匹配规则、`addopts = -v --tb=short`。
- `requirements.txt`：`selenium>=4.49.0`、`pytest>=9.0.0`。
- `run.py`：`python run.py [pytest 参数]`，切到框架根目录后以 `pytest.main(["Cases", "-v", "--tb=short", *argv])` 执行。
- `.gitignore`：忽略 `.idea/`、`.venv/`、`__pycache__/`、`*.py[cod]`、`.pytest_cache/`、`OutPuts/log/`、`OutPuts/screenshots/`、`OutPuts/reports/`。

---

## 三、如何运行

```powershell
cd UUEditorFramework

:: 安装依赖（首次）
pip install -r requirements.txt

:: 跑全部 16 条
python run.py

:: 只跑某需求
python run.py -k R006

:: 跑单条
python -m pytest Cases/test_uu_editor.py::TestUutool::test_Uutool_R011 -q
```

运行产物：
- 日志：`OutPuts/log/YYYY-MM-DD.log`
- 失败截图：`OutPuts/screenshots/{case_id}_FAILED.png`（仅失败时；用例通过不截图，路径同时写入 pytest 报告「失败自动截图」小节）

---

## 四、原单文件与框架对照

| 原 `test_Uutool222.py` | 现位置 |
|---|---|
| `driver` fixture | `Common/plugs/driver_factory.py` + `Cases/conftest.py::driver` |
| `EDITOR_IFRAME` / `EDITOR_BODY` 及各类选择器 | `Locators/uu_locators.py::UuLocator` |
| `_to_editor` / `_to_main` / `_clean_editor` / `_type_lines` / `_select_line` / `_select_all` / `_deselect` | `PageObjects/editor_page.py::EditorPage` |
| `_toolbar` / `_selectbox` / `_click_menu` / `_hover_menu` | `EditorPage.toolbar / selectbox / click_menu / hover_menu`，色块点击独立为 `click_color` |
| `_dialog_field` / `_dialog_input` / `_dialog_placeholder_input` / `_dialog_button` / `_dialog_tab` / `_dialog_select` | `PageObjects/dialog_page.py::DialogPage`（`field / input / input_by_placeholder / button / tab / select`） |
| `_insert_table` / `_context_menu` / `_click_cell` / `_select_cells` / `_fill_table_row` | `EditorPage` 同名方法 |
| `_content` / `take_screenshot` / `_save_failure_shot` / `_auto_shot_on_failure` | `EditorPage.content()` / 用例通过截图已去掉 / `screenshot.py::save_failure_shot` + `conftest.py` 钩子 |
| 用例中的输入数据与预期值 | `TestDatas/uu_datas.py` |

---

## 五、验证结果与注意事项

- 已验证：全量 16 条用例实机执行通过（`16 passed in 473.82s`，Python 3.12.1 / selenium 4.49 / pytest 9.1.1），`OutPuts/screenshots` 无通过截图（0 张）。
- 修复了原脚本 R007 间距断言文案中一处括号错误，断言逻辑与阈值未变。
- 原赛题单文件 `内容_uu编辑器/test_Uutool222.py` 未修改；若赛题要求单文件模板交卷（代码须在 `# test-code-start` ~ `# test-code-end` 之间），需将本框架合并回单文件。
