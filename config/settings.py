# -*- coding: utf-8 -*-
"""环境配置：所有跟环境相关的东西只写在这里，改地址只改这一处。"""
import os

WEB_URL = os.environ.get("WEB_URL", "http://localhost")          # 浏览器打开的前端
API_URL = os.environ.get("API_URL", "http://localhost:8080")     # 接口请求的后端

# Redis（测试环境用它读验证码答案，绕开手输）
REDIS_HOST = os.environ.get("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.environ.get("REDIS_PASSWORD", "pass4Redis")

# 测试账号
ADMIN = ("admin", "admin123")
RY = ("ry", "admin123")

# 接口超时（秒）
TIMEOUT = 15