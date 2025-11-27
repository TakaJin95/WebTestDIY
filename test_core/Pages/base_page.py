class BaseTestCase:
    """测试用例PO基类（服务端仅定义结构）"""
    def __init__(self, case_id, case_name, case_desc):
        self.case_id = case_id
        self.case_name = case_name
        self.case_desc = case_desc
        self.status = "pending"  # pending/running/passed/failed
        self.log = []
        self.start_time = None
        self.end_time = None

    def run(self):
        """执行用例（子类实现）"""
        raise NotImplementedError

    def add_log(self, msg):
        """添加日志"""
        self.log.append(f"[{self.case_id}] {msg}")

    def set_status(self, status):
        """设置用例状态"""
        self.status = status