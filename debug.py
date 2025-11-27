from pathlib import Path
from selenium import webdriver


def find_driver_path():
    current_file = Path(__file__).resolve()
    print(current_file)
    project_root = current_file.parent.parent  #项目根目录
    driver_path = project_root.joinpath("WebTestDIY","test_core","driver","chromedriver.exe")
    return driver_path



driver_path = find_driver_path()
print(driver_path)

driver = webdriver.Chrome(executable_path = driver_path)
driver.get("https://www.baidu.com")