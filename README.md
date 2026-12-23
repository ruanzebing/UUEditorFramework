# UU 工具编辑器 UI 自动化框架

由单文件脚本 `内容_uu编辑器/test_Uutool222.py` 重构而来，保留原有 11 个需求（R001~R011）、16 条用例的全部操作步骤与断言，按「配置 / 定位 / 页面对象 / 数据 / 用例 / 公共支撑」分层组织。

## 一、目录结构

```
UUEditorFramework/
├── Cases/                        ① 用例层（pytest 入口）
│   ├── conftest.py               driver / editor / dialog 夹具 + 失败自动截图钩子
│   └── test_uu_editor.py         16 条用例：test_Uutool_R001 ~ test_Uutool_R011
├── PageObjects/                  ② 页面对象层（业务流程）
│   ├── editor_page.py            EditorPage：正文输入、格式、工具栏、菜单、表格、取正文
│   └── dialog_page.py            DialogPage：对话框输入框 / 按钮 / 标签页 / 下拉 / 源代码
├── Locators/                     ③ 定位层（只放表达式，不放逻辑）
│   └── uu_locators.py            UuLocator：iframe、工具栏、菜单、对话框、表格、颜色面板
├── TestDatas/                    ⑤ 数据层（输入数据 + 预期值 + case_id）
│   └── uu_datas.py               BASE_URL 与 R001~R011 的测试数据
├── Common/                       ④ 公共支撑层
│   ├── config/config.ini         驱动路径、等待时间、被测地址、输出目录
│   └── plugs/
│       ├── base_page.py          BasePage：显式等待、查找、点击、输入、执行脚本
│       ├── driver_factory.py     创建 Chrome（驱动不存在时走 Selenium Manager）
│       ├── get_config.py         读取 config.ini，解析 base_dir 占位
│       ├── get_log.py            按天写日志，同时输出控制台
│       └── screenshot.py         仅失败截图（用例通过后不截图）
├── OutPuts/                      运行产物：log/ 日志、screenshots/ 失败截图、reports/
├── pytest.ini                    pytest 配置（testpaths、参数）
├── requirements.txt              依赖：selenium>=4.49.0、pytest>=9.0.0
├── run.py                        统一执行入口
└── README.md
```

依赖方向是单向的：`Cases → PageObjects → Locators`，`PageObjects → Common.BasePage`，`Cases/PageObjects → TestDatas`。用例文件里不出现任何 `By` / XPath / 定位字符串。

## 二、执行

```powershell
cd UUEditorFramework
python run.py                          # 跑全部 16 条
python run.py -k R006                  # 只跑某需求的用例
python -m pytest Cases/test_uu_editor.py::TestUutool::test_Uutool_R011 -q   # 单条
```

执行结果：
- 截图：用例通过后**不再截图**；`OutPuts/screenshots/` 只在失败时生成 `{case_id}_FAILED.png`
- 日志：`OutPuts/log/YYYY-MM-DD.log`
- 失败时：`pytest_runtest_makereport` 钩子自动保存 `{case_id}_FAILED.png`，并把路径写入报告的「失败自动截图」小节（替代原 `_auto_shot_on_failure` 装饰器）

换机器时只改 `Common/config/config.ini` 的 `chrome_driver`；文件不存在时自动退回 Selenium Manager。

## 三、原单文件 → 框架 对照

| 原 `TestUutool` 中的成员 | 现在的位置 |
|---|---|
| `driver` fixture（function 级，打开 uutool.cn/tinymce） | `Common/plugs/driver_factory.py` + `Cases/conftest.py::driver` |
| `EDITOR_IFRAME` / `EDITOR_BODY` 及各种 `%s` 选择器 | `Locators/uu_locators.py::UuLocator` |
| `_to_editor` / `_to_main` / `_clean_editor` / `_type_lines` / `_select_line` / `_select_all` / `_deselect` | `PageObjects/editor_page.py::EditorPage`（改为实例方法，去掉 `TestUutool.` 前缀） |
| `_toolbar` / `_selectbox` / `_click_menu` / `_hover_menu` | `EditorPage.toolbar / selectbox / click_menu / hover_menu`，颜色面板点击独立为 `click_color` |
| `_dialog_field` / `_dialog_input` / `_dialog_placeholder_input` / `_dialog_button` / `_dialog_tab` / `_dialog_select` | `PageObjects/dialog_page.py::DialogPage`（`field / input / input_by_placeholder / button / tab / select`） |
| `_insert_table` / `_context_menu` / `_click_cell` / `_select_cells` / `_fill_table_row` | `EditorPage` 同名方法（语义不变） |
| `_content` | `EditorPage.content()`；`copy_html()` / `download_html()` / `scroll_into_view()` 从用例里抽成方法 |
| `_save_failure_shot` / `_auto_shot_on_failure` | `Common/plugs/screenshot.py::save_failure_shot` + `Cases/conftest.py` 的 pytest 钩子 |
| `take_screenshot`（用例通过后的截图） | 已去掉，用例结束后不再截图 |
| 各用例里的字面量数据 | `TestDatas/uu_datas.py`（`R001_CASES` ~ `R011_DATA`） |

用例 ID 保持不变（`Uutool_R001_001` 等），并作为 `pytest.mark.parametrize` 的 `ids`，报告里可直接按 ID 对应测试用例表。

## 四、注意

1. 原文件 `内容_uu编辑器/test_Uutool222.py` **没有改动**。赛题说明要求考生代码写在单文件模板的 `# test-code-start` ~ `# test-code-end` 之间，如果最终仍按单文件交卷，需要把本框架的改动合并回去；本目录用于开发、维护和分层验证。
2. 每条用例开头仍保留 `editor.clean()` 清空正文，原因同原脚本：网站会把编辑内容实时保存在浏览器本地，避免上一条用例残留。
3. 修复了原脚本一处断言文案拼接小问题（R007 间距断言的括号），断言逻辑与阈值未变。
4. 已验证：`pytest` 全量 16 条用例在本机实际执行通过（16 passed，约 482s，Python 3.12.1 / selenium 4.49.0 / pytest 9.1.1）。
