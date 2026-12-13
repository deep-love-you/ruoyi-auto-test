# -*- coding: utf-8 -*-
"""数据驱动演示：一个函数，三组数据，跑三次"""
import pytest
import requests
import yaml
import allure
from apis.login import get_captcha
from config.settings import API_URL, TIMEOUT

cases = yaml.safe_load(open("data/login.yaml", encoding="utf-8"))

@allure.feature("登录模块")
@allure.story("参数化登录")
@pytest.mark.parametrize("case", cases, ids=[c["username"] + "-" + c["password"] for c in cases])
def test_login(case):
    uuid, code = get_captcha()
    resp = requests.post(
        API_URL + "/login",
        json={"username": case["username"], "password": case["password"], "code": code, "uuid": uuid},
        timeout=TIMEOUT,
    )
    data = resp.json()
    assert data["code"] == case["expect"], f"预期 {case["expect"]}，实际 {data["code"]}"
