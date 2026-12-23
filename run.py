# coding=utf-8
"""统一执行入口：python run.py            # 跑全部用例
               python run.py -k R006     # 只跑部分用例（参数直接透传给 pytest）
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def main():
    os.chdir(ROOT)  # 保证 pytest 根目录固定在本框架目录，相对路径都能正确解析
    args = ["Cases", "-v", "--tb=short"] + sys.argv[1:]
    return pytest.main(args)


if __name__ == "__main__":
    sys.exit(main())
