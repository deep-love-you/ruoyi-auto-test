# -*- coding: utf-8 -*-
"""最小 Mock 短信接口：监听 9000 端口，任何 POST /sms/send 都返回固定的成功 JSON。

启动：在 api-test 目录下执行
    python mock/mock_sms.py
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class MockSmsHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        # 1. 读掉请求体（避免客户端发送时阻塞）
        length = int(self.headers.get("Content-Length", 0))
        if length:
            self.rfile.read(length)

        # 2. 按我们预先设定好的内容返回
        if self.path == "/sms/send":
            body = {"code": 200, "msg": "发送成功（mock）", "data": {"mock": True}}
            self.send_response(200)
        else:
            body = {"code": 404, "msg": "mock 接口不存在"}
            self.send_response(404)

        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(body, ensure_ascii=False).encode("utf-8"))

    # 不想在终端打印一堆访问日志，可以保持安静
    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print("Mock 短信接口已启动：http://127.0.0.1:9000/sms/send")
    HTTPServer(("127.0.0.1", 9000), MockSmsHandler).serve_forever()
