# coding=utf-8
"""浏览器工厂：统一创建 Chrome，驱动路径、等待时间全部来自 config.ini。"""
import os

from selenium import webdriver
from selenium.webdriver.chrome.service import Service

from Common.plugs.get_config import read_config


def create_driver(headless=False):
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    driver_path = read_config("driver", "chrome_driver")
    if driver_path and os.path.isfile(driver_path):
        service = Service(executable_path=driver_path)
        driver = webdriver.Chrome(service=service, options=options)
    else:
        # 配置的驱动不存在时交给 Selenium Manager 自动匹配
        driver = webdriver.Chrome(options=options)

    try:
        driver.maximize_window()
    except Exception:
        pass

    implicit_wait = int(read_config("driver", "implicit_wait") or 10)
    driver.implicitly_wait(implicit_wait)
    return driver
