class AssertUtils:
    """断言工具（封装通用断言逻辑）"""

    @staticmethod
    def assert_equal(actual, expected, msg="值不相等"):
        """相等断言"""
        try:
            assert actual == expected, f"{msg} | 实际值：{actual} | 期望值：{expected}"
            return True, f"断言成功：{msg}"
        except AssertionError as e:
            return False, str(e)

    @staticmethod
    def assert_contain(actual, expected, msg="内容不包含"):
        """包含断言"""
        try:
            assert expected in str(actual), f"{msg} | 实际值：{actual} | 期望包含：{expected}"
            return True, f"断言成功：{msg}"
        except AssertionError as e:
            return False, str(e)

    @staticmethod
    def assert_success(resp, msg="请求失败"):
        """接口成功断言"""
        try:
            assert resp["success"], f"{msg} | 响应：{resp}"
            return True, f"断言成功：{msg}"
        except AssertionError as e:
            return False, str(e)