import requests
import pytest
from utils.base_request import BASE_URL, get_headers

"""
模块：登录认证接口测试
接口：POST /auth
场景：正常登录、密码错误、账号不存在、参数缺失
"""


class TestLogin:

    def test_login_success(self):
        """正常登录，返回 token"""
        url = f"{BASE_URL}/auth"
        payload = {"username": "admin", "password": "password123"}
        response = requests.post(url, json=payload, headers=get_headers())

        assert response.status_code == 200, f"期望状态码 200，实际：{response.status_code}"
        data = response.json()
        assert "token" in data, "响应体中应包含 token 字段"
        assert len(data["token"]) > 0, "token 不应为空"

    def test_login_wrong_password(self):
        """密码错误，不应返回有效 token"""
        url = f"{BASE_URL}/auth"
        payload = {"username": "admin", "password": "wrongpassword"}
        response = requests.post(url, json=payload, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        # 密码错误时接口返回 "Bad credentials" 而非 token
        assert "token" not in data or data.get("reason") == "Bad credentials", \
            "密码错误时不应返回有效 token"

    def test_login_missing_username(self):
        """缺少 username 字段"""
        url = f"{BASE_URL}/auth"
        payload = {"password": "password123"}
        response = requests.post(url, json=payload, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert "token" not in data, "缺少 username 时不应返回 token"

    def test_login_missing_password(self):
        """缺少 password 字段"""
        url = f"{BASE_URL}/auth"
        payload = {"username": "admin"}
        response = requests.post(url, json=payload, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert "token" not in data, "缺少 password 时不应返回 token"

    def test_login_empty_body(self):
        """空请求体"""
        url = f"{BASE_URL}/auth"
        response = requests.post(url, json={}, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert "token" not in data, "空请求体时不应返回 token"