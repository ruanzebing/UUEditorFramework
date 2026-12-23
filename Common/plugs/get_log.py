# coding=utf-8
"""日志：同时输出到控制台和 OutPuts/log/YYYY-MM-DD.log，进程内只初始化一次。"""
import logging
import os
import time

from Common.plugs.get_config import read_config


class Log:
    _logger = None

    @classmethod
    def get_logger(cls):
        if cls._logger is not None:
            return cls._logger

        log_dir = read_config("path", "log_path")
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)

        logger = logging.getLogger("uu_editor")
        logger.setLevel(logging.DEBUG)
        logger.propagate = False

        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        if log_dir:
            log_file = os.path.join(log_dir, "{0}.log".format(time.strftime("%Y-%m-%d")))
            fh = logging.FileHandler(log_file, "a+", encoding="utf-8")
            fh.setLevel(logging.DEBUG)
            fh.setFormatter(formatter)
            logger.addHandler(fh)

        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(formatter)
        logger.addHandler(ch)

        cls._logger = logger
        return logger


def get_logger():
    return Log.get_logger()


if __name__ == "__main__":
    get_logger().info("日志初始化测试")
