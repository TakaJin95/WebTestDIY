from server.models.base_page import BaseTestCase
from test_core.pages.login_page import LoginPage


class LoginTestCase(BaseTestCase):
    """登录测试用例（仅调用core层PO）"""

    def __init__(self, case_id):
        from test_core.test_cases.case_config import CASE_LIBRARY
        case_info = CASE_LIBRARY.get(case_id)
        super().__init__(case_id, case_info["name"], case_info["desc"])

    def execute(self, runner):
        """执行逻辑（核心：调用core层PO）"""
        # 初始化登录PO
        login_page = LoginPage(debug=runner.debug)

        # 步骤1：执行登录操作
        runner.add_log("步骤1：执行登录操作（用户名：test，密码：123456）")
        login_result = login_page.login("test", "123456")
        for log in login_result["log"]:
            runner.add_log(f"登录断言：{log}")

        if not login_result["success"]:
            return {"success": False}

        # 步骤2：执行登出操作
        runner.add_log("步骤2：执行登出操作")
        token = login_result["resp"]["data"]["token"] if login_result["resp"]["success"] else ""
        logout_result = login_page.logout(token)
        runner.add_log(f"登出结果：{logout_result['success']}")

        return {"success": logout_result["success"]}

    # 兼容服务端的run方法
    def run(self):
        from test_core.runner import CaseRunner
        runner = CaseRunner(self.case_id)
        result = runner.run()
        self.status = result["status"]
        self.log = result["log"]
        self.start_time = result["start_time"]
        self.end_time = result["end_time"]
        return self.status