import pytest


def pytest_configure(config):
    """pytest 配置"""
    config.addinivalue_line("markers", "smoke: 冒烟测试用例")
    config.addinivalue_line("markers", "regression: 回归测试用例")