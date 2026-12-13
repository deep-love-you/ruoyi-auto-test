# -*- coding: utf-8 -*-
"""用户管理用例：演示「有 token」和「没 token」的区别

注意两条用例：
  test_user_list_ok        参数里有 admin_token  → pytest 会自动注入
  test_user_list_no_token  参数里没有            → 不会触发登录
"""
import allure
import requests

from config.settings import API_URL, TIMEOUT


@allure.feature("用户管理")
@allure.story("带 token 查询用户列表")
def test_user_list_ok(admin_token):
    """带 token 能查用户列表"""
    resp = requests.get(
        API_URL + "/system/user/list",
        headers={"Authorization": "Bearer " + admin_token},
        timeout=TIMEOUT,
    )
    data = resp.json()

    assert resp.status_code == 200, f"HTTP 异常：{resp.status_code}"
    assert data["code"] == 200, f"业务码异常：{data}"
    assert data["total"] > 0, "用户列表不该为空"

@allure.feature("用户管理")
@allure.story("不带 token 查询用户列表")
def test_user_list_no_token():
    """不带 token 会被拒绝（401）"""
    resp = requests.get(API_URL + "/system/user/list", timeout=TIMEOUT)
    data = resp.json()

    assert data["code"] == 401, f"预期 401，实际 {data}"

@allure.feature("用户管理")
@allure.story("验证 token 是共用的")
def test_user_query_also_uses_token(admin_token):
    """第三条用例：同样注入 admin_token，验证 token 是共用的"""
    resp = requests.get(
        API_URL + "/system/user/1",
        headers={"Authorization": "Bearer " + admin_token},
        timeout=TIMEOUT,
    )
    data = resp.json()
    assert data["code"] == 200, f"查询用户详情失败：{data}"
    assert data["data"]["userName"] == "admin"

@allure.feature("用户管理")
@allure.story("查询用户详情：ry")
def test_user_detail(admin_token):
    resp = requests.get(
        API_URL + "/system/user/2",
        headers={"Authorization": "Bearer " + admin_token},
        timeout=TIMEOUT,
    )
    data = resp.json()
    assert data["code"] == 200
    assert data["data"]["userName"] == "ry"
    assert data["data"]["status"] == "0"
