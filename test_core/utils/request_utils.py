import requests
from datetime import datetime


class RequestUtils:
    """HTTP请求工具（封装通用请求逻辑）"""

    def __init__(self, base_url="http://localhost:8080"):
        self.base_url = base_url
        self.session = requests.Session()
        self.debug = True  # 调试模式：打印请求/响应

    def send_request(self, method, path, data=None, headers=None):
        """通用请求方法"""
        url = f"{self.base_url}{path}"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 调试日志
        if self.debug:
            print(f"[{timestamp}] 请求：{method.upper()} {url} | 数据：{data}")

        try:
            if method.upper() == "GET":
                resp = self.session.get(url, params=data, headers=headers)
            elif method.upper() == "POST":
                resp = self.session.post(url, json=data, headers=headers)
            else:
                raise ValueError(f"不支持的请求方法：{method}")

            # 调试日志
            if self.debug:
                print(f"[{timestamp}] 响应：状态码={resp.status_code} | 内容={resp.text}")

            return {
                "status_code": resp.status_code,
                "data": resp.json() if resp.headers.get("Content-Type") == "application/json" else resp.text,
                "success": resp.status_code >= 200 and resp.status_code < 300
            }
        except Exception as e:
            if self.debug:
                print(f"[{timestamp}] 请求失败：{str(e)}")
            return {"status_code": 0, "data": str(e), "success": False}

    def set_debug(self, debug):
        """开关调试模式"""
        self.debug = debug