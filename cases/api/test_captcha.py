# -*- coding: utf-8 -*-
"""第一个 pytest 用例：验证码接口

每一行都在做一件事，注释标了它属于「四步骨架」的哪一步。
"""
import allure
import requests

from config.settings import API_URL, TIMEOUT

@allure.feature("登录模块")
@allure.story("验证码管理")
def test_captcha_returns_image():
    """验证码接口应返回 200，且带图片和 uuid"""

    # 【准备】+【执行】：发请求
    resp = requests.get(API_URL + "/captchaImage", timeout=TIMEOUT)
    data = resp.json()

    # 【断言】1：HTTP 层
    assert resp.status_code == 200, f"HTTP 状态码异常：{resp.status_code}"

    # 【断言】2：业务层
    assert data["code"] == 200, f"业务码异常：{data}"

    # 【断言】3：字段存在
    assert "img" in data, "响应里没有图片字段 img"

    # 【断言】4：字段格式
    assert len(data["uuid"]) == 32, f"uuid 长度异常：{data['uuid']}"

    # 【清理】：无（查询接口不改数据，不用清）
