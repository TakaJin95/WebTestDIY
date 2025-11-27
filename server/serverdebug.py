from flask import Flask, request, jsonify

# 初始化 Flask 应用
app = Flask(__name__)

# --------------------------
# 示例1：GET 接口（无参数/带URL参数）
# --------------------------
@app.route("/api/hello", methods=["GET"])
def hello():
    """简单的GET接口，支持URL参数"""
    # 获取URL参数（如 /api/hello?name=张三）
    name = request.args.get("name", "陌生人")  # 无参数时默认值为"陌生人"
    return jsonify({
        "code": 200,
        "msg": "success",
        "data": f"你好，{name}！这是Flask GET接口响应"
    })

# --------------------------
# 示例2：POST 接口（接收JSON参数）
# --------------------------
@app.route("/api/calc", methods=["POST"])
def calc():
    """POST接口：接收JSON参数，执行加法计算"""
    # 1. 校验请求是否为JSON格式
    if not request.is_json:
        return jsonify({
            "code": 400,
            "msg": "错误：请求体必须是JSON格式"
        }), 400

    # 2. 获取JSON参数
    data = request.get_json()
    a = data.get("a")
    b = data.get("b")

    # 3. 参数校验
    if a is None or b is None:
        return jsonify({
            "code": 400,
            "msg": "错误：缺少参数a或b"
        }), 400
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return jsonify({
            "code": 400,
            "msg": "错误：参数a和b必须是数字"
        }), 400

    # 4. 业务逻辑（加法计算）
    result = a + b
    return jsonify({
        "code": 200,
        "msg": "success",
        "data": {
            "a": a,
            "b": b,
            "sum": result
        }
    })

# --------------------------
# 启动服务
# --------------------------
if __name__ == "__main__":
    # host=0.0.0.0：允许外网访问；port=5000：自定义端口
    app.run(host="0.0.0.0", port=9999, debug=True)