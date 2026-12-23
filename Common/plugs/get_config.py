# coding=utf-8
"""读取 Common/config/config.ini。

约定：配置文件里的 base_dir 会在读取时替换成项目根目录（UUEditorFramework/），
因此不管从哪个目录启动 pytest，路径都能正确解析。
"""
import os
from configparser import ConfigParser

# Common/plugs/get_config.py -> 上溯三层得到项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_FILE = os.path.join(BASE_DIR, "Common", "config", "config.ini")


def _resolve(value):
    value = value.replace("base_dir", BASE_DIR)
    return value.replace("/", os.sep)


def read_config(field, key, config_file=CONFIG_FILE):
    """读取 [field] 下的 key，读不到返回空字符串（不抛异常，交由调用方给默认值）。"""
    parser = ConfigParser()
    try:
        parser.read(config_file, encoding="utf-8")
        return _resolve(parser.get(field, key))
    except Exception:
        return ""


if __name__ == "__main__":
    print(BASE_DIR)
    print(read_config("path", "screenshot_path"))
    print(read_config("env", "base_url"))
