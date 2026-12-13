from config.settings import WEB_URL


class LoginPage:  # 首先创建一个类对象，LoginPage.__dict__ 里面有3个方法
    def __init__(self, page):
        self.page = page
        self.username = page.get_by_role("textbox", name="账号")
        self.password = page.get_by_role("textbox", name="密码")
        self.login_btn = page.get_by_role("button", name="登 录")

    def open(self):
        self.page.goto(WEB_URL)

    def fill_login(self, user, pwd):
        self.username.fill(user)
        self.password.fill(pwd)
