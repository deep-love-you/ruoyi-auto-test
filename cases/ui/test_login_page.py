import re
from config.settings import WEB_URL
from playwright.sync_api import expect


def test_login_page(login_page):
    expect(login_page.username).to_be_visible()


def test_home_with_cookie(logged_page):
    logged_page.goto(f"{WEB_URL}/index")
    expect(logged_page).not_to_have_url(re.compile("/login"))
