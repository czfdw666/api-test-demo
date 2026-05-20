import requests
import pytest
from utils.base_request import BASE_URL, get_headers

"""
模块：订单（Booking）接口测试
接口：GET /booking  GET /booking/{id}  POST /booking  PUT /booking/{id}  DELETE /booking/{id}
场景：查询列表、查询详情、新增、修改、删除、参数异常
"""

# 测试数据：新增订单时使用
BOOKING_DATA = {
    "firstname": "张",
    "lastname": "伟",
    "totalprice": 500,
    "depositpaid": True,
    "bookingdates": {
        "checkin": "2025-06-01",
        "checkout": "2025-06-05"
    },
    "additionalneeds": "早餐"
}


@pytest.fixture(scope="module")
def created_booking_id():
    """创建一条订单，返回 id，供后续用例复用"""
    url = f"{BASE_URL}/booking"
    response = requests.post(url, json=BOOKING_DATA, headers=get_headers())
    assert response.status_code == 200, "前置：创建订单失败"
    return response.json()["bookingid"]


class TestGetBookingList:

    def test_get_all_bookings(self):
        """获取所有订单列表，返回非空数组"""
        url = f"{BASE_URL}/booking"
        response = requests.get(url, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list), "返回数据应为列表"
        assert len(data) > 0, "订单列表不应为空"

    def test_get_bookings_filter_by_name(self):
        """按姓名筛选订单"""
        url = f"{BASE_URL}/booking"
        params = {"firstname": "张", "lastname": "伟"}
        response = requests.get(url, params=params, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list), "筛选结果应为列表"

    def test_get_bookings_filter_by_date(self):
        """按入住日期筛选"""
        url = f"{BASE_URL}/booking"
        params = {"checkin": "2025-01-01", "checkout": "2025-12-31"}
        response = requests.get(url, params=params, headers=get_headers())

        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestGetBookingDetail:

    def test_get_booking_by_id(self, created_booking_id):
        """根据 id 查询订单详情，字段完整"""
        url = f"{BASE_URL}/booking/{created_booking_id}"
        response = requests.get(url, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert data["firstname"] == BOOKING_DATA["firstname"]
        assert data["lastname"] == BOOKING_DATA["lastname"]
        assert data["totalprice"] == BOOKING_DATA["totalprice"]
        assert data["depositpaid"] == BOOKING_DATA["depositpaid"]
        assert "bookingdates" in data

    def test_get_booking_not_exist(self):
        """查询不存在的订单 id，返回 404"""
        url = f"{BASE_URL}/booking/99999999"
        response = requests.get(url, headers=get_headers())

        assert response.status_code == 404, f"不存在的 id 应返回 404，实际：{response.status_code}"


class TestCreateBooking:

    def test_create_booking_success(self):
        """正常新增订单，返回 bookingid 和订单信息"""
        url = f"{BASE_URL}/booking"
        response = requests.post(url, json=BOOKING_DATA, headers=get_headers())

        assert response.status_code == 200
        data = response.json()
        assert "bookingid" in data, "返回数据应包含 bookingid"
        assert data["booking"]["firstname"] == BOOKING_DATA["firstname"]
        assert data["booking"]["totalprice"] == BOOKING_DATA["totalprice"]

    def test_create_booking_missing_required_field(self):
        """缺少必填字段 firstname，应返回错误"""
        url = f"{BASE_URL}/booking"
        bad_data = {k: v for k, v in BOOKING_DATA.items() if k != "firstname"}
        response = requests.post(url, json=bad_data, headers=get_headers())

        assert response.status_code in [400, 500], \
            f"缺少必填字段应返回错误，实际状态码：{response.status_code}"

    def test_create_booking_invalid_date_format(self):
        """日期格式错误 —— 记录平台实际行为（缺陷）
        
        预期行为：传入非法日期格式应返回 400/500
        实际行为：Restful Booker 未做日期格式校验，仍返回 200 并创建订单
        结论：该平台存在输入校验缺陷，本用例记录此现象
        """
        url = f"{BASE_URL}/booking"
        bad_data = dict(BOOKING_DATA)
        bad_data["bookingdates"] = {"checkin": "不是日期", "checkout": "也不是"}
        response = requests.post(url, json=bad_data, headers=get_headers())

        # 平台实际返回 200，记录该缺陷行为
        assert response.status_code == 200, f"实际状态码：{response.status_code}"
        data = response.json()
        assert "bookingid" in data, "即使日期非法，平台仍返回了 bookingid（输入校验缺陷）"


class TestUpdateBooking:

    def test_update_booking_success(self, created_booking_id):
        """修改订单，验证修改后字段正确"""
        url = f"{BASE_URL}/booking/{created_booking_id}"
        updated_data = dict(BOOKING_DATA)
        updated_data["firstname"] = "李"
        updated_data["totalprice"] = 888

        response = requests.put(url, json=updated_data, headers=get_headers(with_auth=True))

        assert response.status_code == 200
        data = response.json()
        assert data["firstname"] == "李", "姓名应已更新"
        assert data["totalprice"] == 888, "价格应已更新"

    def test_update_booking_no_auth(self, created_booking_id):
        """未携带认证 token，应返回 403"""
        url = f"{BASE_URL}/booking/{created_booking_id}"
        response = requests.put(url, json=BOOKING_DATA, headers=get_headers(with_auth=False))

        assert response.status_code == 403, f"无认证应返回 403，实际：{response.status_code}"


class TestDeleteBooking:

    def test_delete_booking_no_auth(self, created_booking_id):
        """未携带认证 token 删除，应返回 403"""
        url = f"{BASE_URL}/booking/{created_booking_id}"
        response = requests.delete(url, headers=get_headers(with_auth=False))

        assert response.status_code == 403

    def test_delete_booking_success(self, created_booking_id):
        """正常删除订单，返回 201；再次查询返回 404"""
        url = f"{BASE_URL}/booking/{created_booking_id}"
        response = requests.delete(url, headers=get_headers(with_auth=True))

        assert response.status_code == 201, f"删除成功应返回 201，实际：{response.status_code}"

        # 验证删除后查询返回 404
        check = requests.get(url, headers=get_headers())
        assert check.status_code == 404, "删除后再次查询应返回 404"