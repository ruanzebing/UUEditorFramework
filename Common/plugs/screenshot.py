# coding=utf-8
"""截图工具：仅保留用例失败时的自动截图（_FAILED 后缀）。"""
import os

from Common.plugs.get_config import read_config


def get_screenshot_dir():
    shot_dir = read_config("path", "screenshot_path") or os.path.join(os.getcwd(), "screenshots")
    os.makedirs(shot_dir, exist_ok=True)
    return shot_dir


def save_failure_shot(driver, name):
    """用例失败时保存截图，返回路径（失败时返回原因文字，不抛异常）。"""
    if driver is None:
        return "未生成（driver 为空）"
    try:
        path = os.path.join(get_screenshot_dir(), "{0}_FAILED.png".format(name))
        driver.save_screenshot(path)
        return path
    except Exception as exc:
        return "截图失败：{0}".format(exc)
