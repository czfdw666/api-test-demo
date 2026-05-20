import requests

BASE_URL = "https://restful-booker.herokuapp.com"


def get_token(username="admin", password="password123"):
    """获取认证 token"""
    url = f"{BASE_URL}/auth"
    payload = {"username": username, "password": password}
    response = requests.post(url, json=payload)
    return response.json().get("token")


def get_headers(with_auth=False):
    """返回请求头"""
    headers = {"Content-Type": "application/json"}
    if with_auth:
        token = get_token()
        headers["Cookie"] = f"token={token}"
    return headers