
import requests

# 服务端地址（替换为你的服务器实际IP，本地测试用127.0.0.1）
BASE_URL = "http://192.168.0.101:9999"

def test_get_interface():
    """测试GET接口"""
    print("===== 测试GET接口 =====")
    # 1. 无参数调用
    url = f"{BASE_URL}/api/hello"
    response = requests.get(url)
    print(f"无参数响应：{response.json()}")

    # 2. 带参数调用（URL参数）
    url = f"{BASE_URL}/api/hello?name=李四"
    response = requests.get(url)
    print(f"带参数响应：{response.json()}")

def test_post_interface():
    """测试POST接口（JSON参数）"""
    print("\n===== 测试POST接口 =====")
    url = f"{BASE_URL}/api/calc"

    # 1. 正常参数调用
    json_data = {"a": 10, "b": 20}
    response = requests.post(url, json=json_data)
    print(f"正常参数响应：{response.json()}")

    # 2. 异常参数调用（缺少参数）
    json_data_error = {"a": 10}  # 缺少b
    response = requests.post(url, json=json_data_error)
    print(f"异常参数响应：{response.json()}")

    # 3. 非JSON格式调用（模拟错误请求）
    response = requests.post(url, data="非JSON数据")
    print(f"非JSON请求响应：{response.json()}")

if __name__ == "__main__":
    # 调用测试函数
    test_get_interface()
    test_post_interface()