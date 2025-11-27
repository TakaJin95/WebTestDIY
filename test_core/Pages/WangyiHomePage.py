from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from test_core.utils.create_log import Logger

def visible_wait(driver,ele):
    target_ele = WebDriverWait(driver, 10, poll_frequency=0.2).until(EC.visibility_of_element_located(ele))
    return target_ele

def scroll_to_target_ele(driver,*locator):
    ele = visible_wait(driver,*locator)
    driver.execute_script("arguments[0].scrollIntoView();",ele)
    # print("scroll to target ele end")

    return ele

def is_element_visible(driver, element):
    # 用JS的getBoundingClientRect判断元素是否在视口内
    result = driver.execute_script("""
        var rect = arguments[0].getBoundingClientRect();
        return (
            rect.top >= 0 &&
            rect.left >= 0 &&
            rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
            rect.right <= (window.innerWidth || document.documentElement.clientWidth)
        );
    """, element)
    print(result)
    return result


class WangyiHome_Eles():
    GAME_LIST = (By.XPATH, '//*[@id="topOpen"]/span')
    PHONE_GAME_LIST = (By.XPATH, '//*[@id="topNav"]/div[2]/div[1]/ul/li')
    TOPBOX_PRODUCTS_BUTTON = (By.XPATH, '//*[@class ="topBox f-cb"]/div[1]/a[2]')

class WangyiHome_Ops(WangyiHome_Eles):
    def __init__(self,driver):

        self.url = "https://game.163.com/"
        self.driver = driver
        self.logger = Logger(logger_name="wangyi").get_logger()
        self.logger.info("初始化driver")

    def open_url(self):
        self.driver.get(self.url)
        return self

    def click_gamelist(self):
        target_ele = visible_wait(self.driver,self.GAME_LIST)

        target_ele.click()


    def traverse_phone_game(self):
        eles_list = []
        visible_wait(self.driver,self.PHONE_GAME_LIST)#等待元素加载完成
        eles = self.driver.find_elements(*self.PHONE_GAME_LIST)
        for ele in eles:
            eles_list.append(ele)
        return eles_list

    def return_game_lab(self,ele):
        target_ele = ele.find_element(By.TAG_NAME,"em")
        try:
            class_name = target_ele.get_attribute("class")

        except:
            class_name = None
            self.logger.info("Not find ele's em class name")
        return class_name

    def click_topbox_product(self):
        ele = visible_wait(self.driver,self.TOPBOX_PRODUCTS_BUTTON)
        original_windows = self.driver.window_handles
        self.logger.info(original_windows)
        ele.click()
        while True:
            new_all_windows = self.driver.window_handles
            if len(new_all_windows)-len(original_windows)==1:
                for window in new_all_windows:
                    if window not in original_windows:
                        self.driver.switch_to.window(window)
                        current_handle = self.driver.current_window_handle
                        if current_handle == window:
                            WebDriverWait(self.driver,10,0.1).until(EC.title_is("网易游戏合作产品部-官方网站"))
                            self.logger.info("Switch to 网易游戏合作产品部-官方网站 success")
                            break
                        else:
                            continue
                break
            else:
                continue
        return current_handle





class WangyiHome_Svc(WangyiHome_Ops):
    def is_hot_game(self):

        self.open_url()
        self.click_gamelist()
        eles = self.traverse_phone_game()
        for ele in eles:
            game_name = ele.find_element(By.TAG_NAME,"a").text
            icon_name = self.return_game_lab(ele)
            if icon_name == "icon-H":
                self.logger.info(f"{game_name} is hot game")
            elif icon_name == "icon-N":
                self.logger.info(f"{game_name} is new game")

            elif icon_name == "icon-1st":
                self.logger.info(f"{game_name} is NO.1 hot game")
            else:
                self.logger.info(f"{game_name} is no lab game")

    def goto_productpage(self):
        self.open_url()
        self.click_topbox_product()




if __name__ == '__main__':
    driver = webdriver.Chrome(executable_path="../driver/chromedriver.exe")
    # driver.maximize_window()
    wangyi = WangyiHome_Svc(driver)
    wangyi.is_hot_game()
    driver.close()


