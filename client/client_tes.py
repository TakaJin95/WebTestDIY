import requests
import socketio
import sys

# 连接服务端SocketIO
sio = socketio.Client()

# 服务端地址
SERVER_URL = ("http://192.168.0.101:9999")

# 连接成功
@sio.event
def connect():
    print("客户端已连接到服务端")

# 断开连接
@sio.event
def disconnect():
    print("客户端已断开连接")

# 接收任务状态
@sio.event
def task_status(data):
    print(f"\n【任务状态更新】")
    print(f"任务ID：{data.task_id}")
    print(f"状态：{data.status}")
    print(f"进度：{data.progress}%")
    print(f"当前轮次：{data.current_round}")
    print(f"当前用例：{data.current_case}")
    print(f"最新日志：{data.logs[-1] if data.logs else '无'}")

if __name__ == "__main__":

    # 连接服务端
    sio.connect(SERVER_URL)
    # 保持连接
    # sio.wait()

    reports = requests.get("http://192.168.0.101:9999/get_task/<task_id>")
    print(reports.text)
    sio.disconnect()

