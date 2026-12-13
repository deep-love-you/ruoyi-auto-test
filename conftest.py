# -*- coding: utf-8 -*-
"""pytest 全局配置：这里定义的 fixture，所有测试文件都能直接用。

conftest.py 是 pytest 的约定文件名，放在项目根目录，自动生效。
"""
import os

import pytest
from config.settings import WEB_URL
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from apis.login import login
from config.settings import ADMIN
from pages.login_page import LoginPage


# admin的token
@pytest.fixture(scope="session")  # fixture省去手动实例化，并且在所有用例中共用
def admin_token():
    """整个测试会话只登录一次，所有用例共用同一个 token"""
    print("\n>>> 正在登录 admin（这行只应出现一次）")
    return login(*ADMIN)


# 浏览器，只启动一次，在所有用例中共用
@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:  # with...as 语句，自动管理资源，确保浏览器在用例跑完后关闭
        browser = p.chromium.launch()  # 启动浏览器
        yield browser  # 把浏览器递出去
        browser.close()  # 用例跑完再关浏览器


# 标签页，每个用例都创建一个新页，用例跑完后关闭context,连同所有标签页也关闭
@pytest.fixture()
def page(browser):
    context = browser.new_context()
    yield context.new_page()
    context.close()


# 登录页
@pytest.fixture
def login_page(page):
    # python会建一个根据LoginPage模板，创建一个空的实例对象，记作lp，自动调用__init__(lp, page)方法
    # 往lp.__dict__ 里面写入4个属性，分别是page, username, password, login_btn
    lp = LoginPage(page)
    # python会先尝试在lp.__dict__ 里面查找open方法，如果没有，再去LoginPage.__dict__ 里面查找open方法
    # 因为是通过实例lp调用open方法，所以open方法的self参数会自动绑定到lp，生成绑定方法lp.open⟺LoginPage.open绑定了lp
    # 等价于LoginPage.open(lp)
    lp.open()
    return lp


# 已登录admin的页面
@pytest.fixture
def logged_page(page, admin_token):
    domain = urlparse(WEB_URL).hostname #urlparse（解析网址的库，能把协议、域名、端口拆开）,这样以后换ip，这里也不用改
    page.context.add_cookies([{
        "name": "Admin-Token",  # 若依存在 Cookie 里的名字
        "value": admin_token,  # 接口登录拿到的 token
        "domain": domain,
        "path": "/",
    }])
    return page


# ============ 失败自动截图 ============
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例失败时自动截图，存到 screenshots/ 目录

    钩子：pytest 每跑完一个阶段都会调一次，这里只在「执行阶段失败」时截图。
    """
    outcome = yield                   # 先让 pytest 把结果算出来
    report = outcome.get_result()     # 拿到本阶段的结果

    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            os.makedirs("screenshots", exist_ok=True)
            path = f"screenshots/{item.name}.png"
            try:
                page.screenshot(path=path, full_page=True)
                print(f"\n>>> 已截图：{path}")
            except Exception as e:     # noqa: BLE001
                print(f"\n>>> 截图失败：{e}")
