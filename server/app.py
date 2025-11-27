from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from server.controllers.task_controller import create_task, get_task
from test_core.test_cases.case_config import CASE_LIBRARY  # 导入core下的用例配置
from server.config import FLASK_HOST, FLASK_PORT

# 初始化Flask和SocketIO
app = Flask(__name__)
app.config.from_object("server.config")
socketio = SocketIO(app, cors_allowed_origins="*")

# 全局客户端连接池
CLIENTS = {}


# Web UI页面
@app.route("/")
def index():
    """主页面（加载core下的用例清单）"""
    cases = {k: {"name": v["name"], "desc": v["desc"]} for k, v in CASE_LIBRARY.items()}
    return render_template("index.html", cases=cases)


# 创建测试任务接口
@app.route("/create_task", methods=["POST"])
def create_task_api():
    """创建测试任务"""
    data = request.json
    case_ids = data.get("case_ids", [])
    rounds = int(data.get("rounds", 1))
    target_email = data.get("target_email")
    cc_email = data.get("cc_email", "")

    if not case_ids or not target_email:
        return jsonify({"code": 400, "msg": "用例和目标邮箱不能为空"})

    # 创建任务
    task_id = create_task(case_ids, rounds, target_email, cc_email)
    return jsonify({"code": 200, "msg": "任务创建成功", "task_id": task_id})


# 获取任务状态接口传入taskid返回tsak 状态
@app.route("/get_task/<task_id>", methods=["GET"])
def get_task_api(task_id):
    """获取任务状态"""
    task = get_task(task_id)
    if not task:
        return jsonify({"code": 404, "msg": "任务不存在"})#无参数时

    return jsonify({
        "code": 200,
        "data": {
            "task_id": task.task_id,
            "status": task.status,
            "progress": task.progress,
            "current_case": task.current_case,
            "current_round": task.current_round,
            "logs": task.logs
        }
    })


# Socket连接处理
@socketio.on("connect")
def handle_connect():
    """客户端连接"""
    client_id = request.sid
    CLIENTS[client_id] = {"connected": True}
    emit("connect_response", {"msg": "连接成功", "client_id": client_id})


@socketio.on("disconnect")
def handle_disconnect():
    """客户端断开连接"""
    client_id = request.sid
    if client_id in CLIENTS:
        del CLIENTS[client_id]


@socketio.on("subscribe_task")
def handle_subscribe_task(task_id):
    """订阅任务状态（实时推送）"""
    client_id = request.sid
    CLIENTS[client_id]["subscribed_task"] = task_id


# 定时推送任务状态（每秒）
def push_task_status():
    """推送任务状态到订阅的客户端"""
    while True:
        socketio.sleep(1)
        # 遍历所有客户端，推送订阅的任务状态
        for client_id, client_info in CLIENTS.items():
            if "subscribed_task" in client_info:
                task_id = client_info["subscribed_task"]
                task = get_task(task_id)
                if task:
                    socketio.emit(
                        "task_status",
                        {
                            "task_id": task.task_id,
                            "status": task.status,
                            "progress": task.progress,
                            "current_case": task.current_case,
                            "current_round": task.current_round,
                            "logs": task.logs[-100:]  # 只推送最新100条日志
                        },
                        room=client_id
                    )


# 启动状态推送线程
socketio.start_background_task(push_task_status)

if __name__ == "__main__":
    socketio.run(app, host=FLASK_HOST, port=FLASK_PORT, debug=True)
