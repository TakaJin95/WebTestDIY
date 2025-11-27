import pytest
from test_core.Pages.WangyiHomePage import WangyiHome_Svc
from selenium import webdriver

from pathlib import Path



@pytest.fixture()
def f():
    print("前置操作")
    yield
    print("后置操作")

@pytest.fixture(scope="session")
def use_driver():
    print("准备driver")
    driver_path = r"D:\A_Codes\WebTestDIY\test_core\driver\chromedriver.exe"
    print(driver_path)

    driver = webdriver.Chrome(executable_path = driver_path)

    yield driver
    driver.quit()




# @pytest.mark.skip()

def test_case1():
    print("============case_1")
    print("10")


@pytest.mark.skip()
@pytest.mark.usefixtures("f")
def test_case5():
    pass

# @pytest.mark.skip()
@pytest.mark.usefixtures("use_driver")
def test_goto_productpage(use_driver):
    driver = use_driver
    wangyi = WangyiHome_Svc(driver)
    wangyi.goto_productpage()


# @pytest.mark.skip()
@pytest.mark.usefixtures("use_driver")
def test_hot_game(use_driver):
    driver = use_driver
    wangyi = WangyiHome_Svc(driver)
    wangyi.is_hot_game()



if __name__ == '__main__':
    find_driver_path()

