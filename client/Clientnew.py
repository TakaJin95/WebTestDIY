import socket
import struct

# 配置项（替换为服务端实际IP）
SERVER_HOST = "192.168.0.100"  # 服务端内网IP
SERVER_PORT = 9999
BUFFER_SIZE = 4096
ENCODING = "utf-8"


# 发送指令并接收响应
def send_command(cmd: str):
    # 创建TCP Socket
    client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # 连接服务端
        client_sock.connect((SERVER_HOST, SERVER_PORT))
        print(f"✅ 成功连接到服务端：{SERVER_HOST}:{SERVER_PORT}")

        # 1. 编码指令并获取长度
        cmd_bytes = cmd.encode(ENCODING)
        cmd_length = len(cmd_bytes)

        # 2. 发送指令长度（4字节大端序整数）
        client_sock.send(struct.pack("!I", cmd_length))
        # 3. 发送实际指令
        client_sock.send(cmd_bytes)
        print(f"📤 发送指令：{cmd}")

        # 4. 接收响应长度（4字节）
        len_bytes = client_sock.recv(4)
        if not len_bytes:
            raise ConnectionAbortedError("服务端提前断开连接")
        response_length = struct.unpack("!I", len_bytes)[0]

        # 5. 接收响应内容
        response_bytes = b""
        while len(response_bytes) < response_length:
            chunk = client_sock.recv(min(response_length - len(response_bytes), BUFFER_SIZE))
            if not chunk:
                raise ConnectionAbortedError("响应传输中断")
            response_bytes += chunk
        response_str = response_bytes.decode(ENCODING, errors="ignore")

        # 6. 解析并展示响应
        status, msg, data = response_str.split("|", 2)
        print("\n===== 响应结果 =====")
        print(f"状态：{status}")
        print(f"信息：{msg}")
        print(f"数据：{data}")

    except Exception as e:
        print(f"❌ 交互失败：{str(e)}")
    finally:
        client_sock.close()

if __name__ == "__main__":
    # 示例1：加法指令
    # send_command("add:10,20")

    # 示例2：回显指令
    # send_command("echo:Hello Socket!")

    # 示例3：异常测试指令
    send_command("<ExecuteTestCase,0>")

    # 示例4：无效指令
    # send_command("invalid:test")