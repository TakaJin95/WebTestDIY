$(document).ready(function() {
    // 初始化SocketIO连接
    const socket = io();
    let currentTaskId = null;

    // 连接成功
    socket.on("connect_response", function(data) {
        console.log("Socket连接成功：", data);
    });

    // 开始测试按钮点击事件
    $("#start-test").click(function() {
        // 获取选中的用例
        const caseIds = [];
        $("input[name='case']:checked").each(function() {
            caseIds.push($(this).val());
        });

        // 验证输入
        if (caseIds.length === 0) {
            alert("请至少选择一个测试用例！");
            return;
        }

        const rounds = $("#rounds").val();
        const targetEmail = $("#target_email").val();
        const ccEmail = $("#cc_email").val();

        if (!targetEmail) {
            alert("请输入目标邮箱！");
            return;
        }

        // 创建测试任务
        $.ajax({
            url: "/create_task",
            method: "POST",
            contentType: "application/json",
            data: JSON.stringify({
                case_ids: caseIds,
                rounds: rounds,
                target_email: targetEmail,
                cc_email: ccEmail
            }),
            success: function(res) {
                if (res.code === 200) {
                    currentTaskId = res.task_id;
                    $("#task_id").text(currentTaskId);
                    // 订阅任务状态
                    socket.emit("subscribe_task", currentTaskId);
                    alert("任务创建成功！");
                } else {
                    alert("任务创建失败：" + res.msg);
                }
            },
            error: function() {
                alert("请求失败，请检查服务是否正常！");
            }
        });
    });

    // 接收任务状态推送
    socket.on("task_status", function(data) {
        // 更新状态显示
        $("#task_status").text(data.status);
        $("#current_round").text(data.current_round);
        $("#current_case").text(data.current_case || "-");
        $("#progress").css("width", data.progress + "%");
        $("#progress-text").text(data.progress + "%");

        // 更新日志
        if (data.logs && data.logs.length > 0) {
            const logContent = data.logs.join("\n");
            $("#log-content").text(logContent);
            // 滚动到日志底部
            $("#log-content").scrollTop($("#log-content")[0].scrollHeight);
        }
    });
});