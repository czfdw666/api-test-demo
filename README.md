# 接口测试实战项目 — Restful Booker

基于 Python + Requests + pytest 的接口测试练习项目，测试对象为开源练习平台 [Restful Booker](https://restful-booker.herokuapp.com)。

## 项目背景

Restful Booker 是专为测试练习设计的酒店预订系统，提供认证、订单增删改查等完整 RESTful 接口，适合接口测试入门练习。

## 技术栈

| 工具 | 用途 |
|------|------|
| Python 3.x | 编程语言 |
| Requests | 发送 HTTP 请求 |
| pytest | 测试框架，管理和执行用例 |
| pytest-html | 生成 HTML 测试报告 |

## 项目结构

```
api-test-demo/
├── test_cases/
│   ├── test_login.py       # 登录认证接口测试（5条用例）
│   └── test_booking.py     # 订单 CRUD 接口测试（11条用例）
├── utils/
│   └── base_request.py     # 公共工具：BASE_URL、请求头、token 获取
├── conftest.py             # pytest 配置
├── pytest.ini              # pytest 运行参数
├── requirements.txt        # 依赖列表
└── README.md
```

## 测试覆盖

**登录接口（POST /auth）**
- 正常登录返回 token
- 密码错误不返回 token
- 缺少 username / password 字段
- 空请求体

**订单接口（/booking）**
- 获取全部订单列表
- 按姓名、日期筛选订单
- 根据 id 查询详情 & 查询不存在的 id（404）
- 新增订单（正常 / 缺少必填字段 / 日期格式错误）
- 修改订单（正常 / 未认证返回 403）
- 删除订单（未认证返回 403 / 正常删除后验证 404）

## 快速开始

**1. 克隆项目**
```bash
git clone https://github.com/czfdw666/api-test-demo.git
cd api-test-demo
```

**2. 安装依赖**
```bash
pip install -r requirements.txt
```

**3. 运行所有测试**
```bash
pytest
```

**4. 生成 HTML 报告**
```bash
pytest --html=reports/report.html --self-contained-html
```

打开 `reports/report.html` 查看可视化测试报告。

## 运行截图

执行 `pytest` 后终端输出示例：

```
test_cases/test_login.py::TestLogin::test_login_success         PASSED
test_cases/test_login.py::TestLogin::test_login_wrong_password  PASSED
test_cases/test_login.py::TestLogin::test_login_missing_username PASSED
...
16 passed in 8.32s
```

---

> 本项目为个人学习练习项目，测试对象为公开练习平台，不涉及任何真实业务数据。