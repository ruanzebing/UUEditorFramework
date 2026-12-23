# coding=utf-8
"""用例层公共夹具：

- driver  : 每条用例启动一次浏览器并打开编辑器页面（与原单文件版 scope="function" 一致）
- editor  : EditorPage 页面对象
- dialog  : DialogPage 页面对象
- 失败自动截图：pytest_runtest_makereport 钩子，用例失败时自动存图并写进报告
"""
import pytest

from Common.plugs.driver_factory import create_driver
from Common.plugs.get_config import read_config
from Common.plugs.get_log import get_logger
from Common.plugs.screenshot import save_failure_shot
from PageObjects.dialog_page import DialogPage
from PageObjects.editor_page import EditorPage

logger = get_logger()


@pytest.fixture(scope="function")
def driver():
    logger.info("========== 打开浏览器，进入 UU 工具编辑器 ==========")
    drv = create_driver()
    drv.get(read_config("env", "base_url"))
    yield drv
    drv.quit()
    logger.info("========== 关闭浏览器 ==========")


@pytest.fixture(scope="function")
def editor(driver):
    return EditorPage(driver)


@pytest.fixture(scope="function")
def dialog(driver):
    return DialogPage(driver)


def _get_case_id(item):
    """优先取参数化里的 case_id，取不到就用用例名。"""
    callspec = getattr(item, "callspec", None)
    if callspec:
        for key in ("case", "data"):
            value = callspec.params.get(key)
            if isinstance(value, dict) and value.get("case_id"):
                return value["case_id"]
    return item.name


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    driver = item.funcargs.get("driver")
    case_id = _get_case_id(item)
    shot = save_failure_shot(driver, case_id)
    logger.error("用例 %s 执行失败，失败截图：%s", case_id, shot)
    report.sections.append(("失败自动截图", shot))
