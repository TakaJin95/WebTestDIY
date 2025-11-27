from server.models.base_page import BaseTestCase
from test_core.pages.login_page import LoginPage
from test_core.pages.query_page import QueryPage


class QueryTestCase(BaseTestCase):
    """数据查询测试用例"""

    def __init__(self, case_id):
        from test_core.test_cases.case_config import CASE_LIBRARY
        case_info = CASE_LIBRARY.get(case_id)
        super().__init__(case_id, case_info["name"], case_info["desc"])

    def execute(self, runner):
        """执行逻辑"""
        # 先登录获取token
        runner.add_log("步骤1：登录获取token")
        login_page = LoginPage(debug=runner.debug)
        login_result = login_page.login("test", "123456")
        if not login_result["success"]:
            runner.add_log("登录失败，终止查询测试")
            return {"success": False}

        # 步骤2：执行数据查询
        runner.add_log("步骤2：执行数据查询（参数：type=1）")
        token = login_result["resp"]["data"]["token"]
        query_page = QueryPage(debug=runner.debug)
        query_result = query_page.query_data(token, {"type": 1})

        for log in query_result["log"]:
            runner.add_log(f"查询断言：{log}")

        return {"success": query_result["success"]}

    def run(self):
        from test_core.runner import CaseRunner
        runner = CaseRunner(self.case_id)
        result = runner.run()
        self.status = result["status"]
        self.log = result["log"]
        self.start_time = result["start_time"]
        self.end_time = result["end_time"]
        return self.status