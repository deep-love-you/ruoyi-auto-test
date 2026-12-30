# -*- coding: utf-8 -*-
"""并发测试：两个请求同时用同一个用户名新增用户，预期只成功一个。"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
import requests

from config.settings import API_URL, TIMEOUT


@pytest.mark.xfail(
    reason="已知缺陷 BUG-005（禅道 #5）：并发同名新增两个都成功",
    strict=True,
)
def test_create_same_username_concurrently(admin_token):
    gate = Barrier(2)  # 两个线程都到达这里，再一起继续（起跑线）

    payload = {
        "userName": "race_test_01",
        "nickName": "并发测试",
        "password": "abc12345",
        "deptId": 103,
        "status": "0",
    }
    headers = {"Authorization": "Bearer " + admin_token}

    def create():
        gate.wait()  # 等另一个线程也准备好
        return requests.post(
            API_URL + "/system/user",
            headers=headers,
            json=payload,
            timeout=TIMEOUT,
        ).json()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: create(), range(2)))

    success = sum(1 for r in results if r.get("code") == 200)
    assert success == 1, f"预期只成功 1 个，实际：{results}"
