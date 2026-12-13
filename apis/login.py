# -*- coding: utf-8 -*-
"""登录接口封装（接口层）

对外只暴露两个函数：
    get_captcha()      → 取一张验证码，返回 (uuid, 答案)
    login(user, pwd)   → 登录成功返回 token，失败直接抛异常

用例层以后只需要：token = login("admin", "admin123")
"""
import socket
import requests
from config.settings import API_URL, TIMEOUT
from config.settings import REDIS_HOST, REDIS_PORT, REDIS_PASSWORD


# ---------------- 内部工具：从 Redis 读验证码答案 ----------------
def _redis_get(key):
    """测试环境专用：直接读 Redis 里存的验证码答案，省得手看图"""
    s = socket.create_connection((REDIS_HOST, REDIS_PORT), timeout=3)
    s.settimeout(3)

    def read_reply():
        line = b""
        while not line.endswith(b"\r\n"):
            c = s.recv(1)
            if not c:
                break
            line += c
        t, rest = line[:1], line[1:-2]
        if t in (b"+", b"-", b":"):
            return rest.decode(errors="replace")
        if t == b"$":
            n = int(rest)
            if n == -1:
                return None
            data = b""
            while len(data) < n + 2:
                data += s.recv(n + 2 - len(data))
            return data[:n].decode(errors="replace")
        return line.decode(errors="replace")

    def send(*args):
        out = b"*%d\r\n" % len(args)
        for a in args:
            b = str(a).encode()
            out += b"$%d\r\n" % len(b) + b + b"\r\n"
        s.sendall(out)
        return read_reply()

    send("AUTH", REDIS_PASSWORD)
    value = send("GET", key)
    s.close()

    # Redis 里存的是带引号的 JSON 字符串，去掉引号
    if isinstance(value, str) and value.startswith('"') and value.endswith('"'):
        value = value[1:-1]
    return value


# ---------------- 对外接口 ----------------
def get_captcha():
    """取一张新验证码，返回 (uuid, 答案)"""
    resp = requests.get(API_URL + "/captchaImage", timeout=TIMEOUT)
    data = resp.json()
    assert data["code"] == 200, f"取验证码失败：{data}"
    return data["uuid"], _redis_get("captcha_codes:" + data["uuid"])


def login(username, password):
    """登录，成功返回 token；失败抛异常"""
    uuid, code = get_captcha()
    resp = requests.post(
        API_URL + "/login",
        json={"username": username, "password": password, "code": code, "uuid": uuid},
        timeout=TIMEOUT,
    )
    data = resp.json()
    assert data["code"] == 200, f"登录失败：{data}"
    return data["token"]
