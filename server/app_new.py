import socket
import threading
import struct
from typing import Optional
import subprocess
import os
import sys
import time

import msvcrt  # Windows专用

# 全局配置
HOST = "0.0.0.0"
PORT = 9999
BUFFER_SIZE = 4096
ENCODING = "utf-8"


def check_environment():
    print(f"Python解释器: {sys.executable}")
    print(f"工作目录: {os.getcwd()}")
    try:
        import pytest
        print(f"pytest版本: {pytest.__version__}")
    except ImportError:
        print("无法导入pytest")

    test_file = "D:\\A_Codes\\WebTestDIY\\test_core\\test_cases\\test_case1.py"
    if os.path.exists(test_file):
        print(f"测试文件存在: {test_file}")
        with open(test_file, 'r') as f:
            first_line = f.readline()
            print(f"测试文件首行: {first_line.strip()}")
    else:
        print(f"测试文件不存在: {test_file}")

class ServerThread(threading.Thread):
    """Socket服务器线程类"""

    def __init__(self, host: str = HOST, port: int = PORT):
        super().__init__(name="SocketServerThread", daemon=True)
        self.host = host
        self.port = port
        self.server_sock: Optional[socket.socket] = None
        self.is_running = False
        self.client_threads = []

    def run(self) -> None:
        """线程核心逻辑：启动服务器并监听连接"""
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_sock.bind((self.host, self.port))
            self.server_sock.listen(10)
            self.is_running = True
            print(f"服务器线程启动成功，监听 {self.host}:{self.port}")
            print(f"服务器本机IP：{socket.gethostbyname(socket.gethostname())}")

            while self.is_running:
                try:
                    self.server_sock.settimeout(1.0)
                    client_sock, client_addr = self.server_sock.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_sock, client_addr),
                        name=f"Client-{client_addr[0]}:{client_addr[1]}"
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    self.client_threads.append(client_thread)
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.is_running:
                        print(f"接收客户端连接失败：{str(e)}")

        except Exception as e:
            print(f"服务器线程异常：{str(e)}")
        finally:
            self.stop()

    def handle_client(self, client_sock: socket.socket, client_addr: tuple) -> None:
        """处理单个客户端的交互逻辑（核心业务）"""
        print(f"✅ 新客户端连接：{client_addr}")
        try:
            # 接收指令长度（4字节大端序整数）
            len_bytes = self.recv_exact(client_sock, 4)
            cmd_length = struct.unpack("!I", len_bytes)[0]

            # 接收实际指令
            cmd_bytes = self.recv_exact(client_sock, cmd_length)
            cmd = cmd_bytes.decode(ENCODING, errors="ignore").strip()
            print(f"收到 {client_addr} 指令：{cmd}")

            # 处理指令
            result = self.process_command(cmd)

            # 返回响应
            response_str = f"{result['status']}|{result['msg']}|{result['data']}"
            response_bytes = response_str.encode(ENCODING)
            client_sock.send(struct.pack("!I", len(response_bytes)))
            client_sock.send(response_bytes)
            print(f"向 {client_addr} 返回结果：{response_str}")

        except Exception as e:
            print(f"处理 {client_addr} 出错：{str(e)}")
            # 发送错误响应
            error_msg = f"failed|{str(e)}|"
            error_bytes = error_msg.encode(ENCODING)
            client_sock.send(struct.pack("!I", len(error_bytes)))
            client_sock.send(error_bytes)
        finally:
            client_sock.close()
            print(f"客户端 {client_addr} 连接关闭")

    def recv_exact(self, sock: socket.socket, length: int) -> bytes:
        """确保接收固定长度的字节数据，解决截断问题"""
        data = b""
        while len(data) < length and self.is_running:
            chunk = sock.recv(min(length - len(data), BUFFER_SIZE))
            if not chunk:
                raise ConnectionAbortedError("客户端提前断开连接")
            data += chunk
        return data

    def run_pytest_test(self, test_file: str, test_name: str) -> dict:
        """执行指定的pytest测试用例（Windows兼容版）"""
        output_lines = []
        process = None

        try:
            test_file_path = r"D:\A_Codes\WebTestDIY\test_core\test_cases\test_case1.py"
            print(f"测试文件路径：{test_file_path}")

            if not os.path.exists(test_file_path):
                return {
                    "status": "failed",
                    "msg": f"测试文件不存在: {test_file_path}",
                    "data": ""
                }
            print("文件存在")
            if test_name == '':
                process = subprocess.Popen(
                    [sys.executable, "-m", "pytest", "-s", "-o", "log_cli=true", test_file_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,  # 重定向stderr到stdout
                    text=True,
                    bufsize=1,  # 行缓冲
                    # universal_newlines=True,  # 与text=True相同
                    encoding='utf-8',
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP

                )
            else:
                # 启动pytest进程，将stderr重定向到stdout，使用行缓冲
                process = subprocess.Popen(
                    [sys.executable, "-m", "pytest", "-s", "-o", "log_cli=true", f'{test_file_path}::{test_name}'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,  # 重定向stderr到stdout
                    text=True,
                    bufsize=1,  # 行缓冲
                    # universal_newlines=True,  # 与text=True相同
                    encoding='utf-8',
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
                )

            output_lines = []
            print("开始读取...")

            # 实时读取输出
            while True:
                line = process.stdout.readline()
                if line:
                    print(f"OUTPUT: {line.strip()}")
                    output_lines.append(line)
                else:
                    # 如果没有读到数据，检查进程是否结束
                    if process.poll() is not None:
                        break

            return_code = process.returncode
            full_output = ''.join(output_lines)

            print(f"✅ 测试执行完成，返回码: {return_code}")

            # 根据返回码判断测试结果
            if return_code == 0:
                return {
                    "status": "success",
                    "msg": "测试通过",
                    "data": full_output
                }
            else:
                return {
                    "status": "failed",
                    "msg": "测试失败",
                    "data": full_output
                }

        except Exception as e:
            error_msg = f"测试执行异常: {str(e)}"
            print(f"{error_msg}")
            return {
                "status": "failed",
                "msg": error_msg,
                "data": ''.join(output_lines)
            }

        finally:
            if process:
                process.stdout.close()
                if process.poll() is None:
                    process.terminate()

    def process_command(self, cmd: str) -> dict:
        """业务逻辑：解析指令并执行"""
        result = {"status": "success", "msg": "", "data": ""}
        try:
            if not cmd:
                raise ValueError("空指令")

            cmd_type, *params = cmd.split(":", 1)
            params = params[0] if params else ""

            if cmd_type == "<ExecuteTestCase,0>":
                print("开始执行测试case1 - test_goto_productpage")
                test_result = self.run_pytest_test("test_case1.py",'')
                result = test_result


            elif cmd_type == "<ExecuteTestCase,1>":
                print("开始执行测试case1 - test_goto_productpage")
                test_result = self.run_pytest_test("test_case1.py", "test_case1")
                result = test_result
            else:
                result["status"] = "failed"
                result["msg"] = f"不支持的指令：{cmd_type}"

        except Exception as e:
            result["status"] = "failed"
            result["msg"] = str(e)
        return result

    def stop(self) -> None:
        """优雅停止服务器"""
        if self.is_running:
            self.is_running = False
            print("\n正在停止服务器...")
            if self.server_sock:
                self.server_sock.close()
            for thread in self.client_threads:
                if thread.is_alive():
                    thread.join(timeout=1.0)
            print("✅ 服务器已停止")




if __name__ == "__main__":
    server = ServerThread(host=HOST, port=PORT)
    server.start()
    print("服务器已启动，按 'q' 停止服务器...")

    try:
        while server.is_alive():
            # 非阻塞检查键盘输入
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').lower()
                if key == 'q':
                    print("\n收到停止指令...")
                    break
            time.sleep(0.1)  # 避免CPU占用过高
    except KeyboardInterrupt:
        print("\n收到中断信号...")
    finally:
        server.stop()
        server.join(timeout=2.0)
        print("程序退出")