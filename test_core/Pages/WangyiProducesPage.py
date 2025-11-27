import time
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from WangyiHomePage import visible_wait,WangyiHome_Svc,scroll_to_target_ele,is_element_visible
from selenium.webdriver.common.action_chains import ActionChains




class WangyiProduces_Eles(WangyiHome_Svc):

    LANRENSHA_IMG = (By.XPATH, '//*[@id="tpl"]/div[1]/div[5]/div/div/div[1]/div/div[1]/a/div/div[1]/img')
    LANRENSHA_DOWNLOAD = (By.XPATH,'//*[@id="tpl"]/div[1]/div[5]/div/div/div[1]/div/div[1]/a/div/div[1]/div/p')


class WangyiProduces_Ops(WangyiProduces_Eles):
    def __init__(self,driver):
        super().__init__(driver)
        self.action = ActionChains(driver)

    def hold_on_langren_img(self):
        # ele = scroll_to_target_ele(self.driver,self.LANRENSHA_IMG)#js方式
        ele = visible_wait(self.driver,self.LANRENSHA_IMG)
        self.action.move_to_element(ele).perform()
        time.sleep(2)#展示悬停效果，可以注释掉

    def goto_download_langren(self):
        ele = visible_wait(self.driver,self.LANRENSHA_DOWNLOAD)
        original_windows = self.driver.window_handles
        ele.click()
        current_handle = self.driver.current_window_handle
        while True:
            new_all_windows = self.driver.window_handles
            if len(new_all_windows) - len(original_windows) == 1:
                for window in new_all_windows:
                    if window not in original_windows:
                        self.driver.switch_to.window(window)
                        current_handle = self.driver.current_window_handle
                        if current_handle == window:
                            try:
                                WebDriverWait(self.driver, 10, 0.1).until(EC.title_is("《狼人杀-官方正版》官方网站-每次组局只为与你相遇！"))
                            except:
                                print("title not is 《狼人杀-官方正版》官方网站-每次组局只为与你相遇！")
                            print("Switch to 《狼人杀-官方正版》官方网站-每次组局只为与你相遇！ page success")
                            break
                        else:
                            continue
                break
            else:
                continue

        return current_handle



class WangyiProduces(WangyiProduces_Ops):
    pass





if __name__ == '__main__':
    driver = webdriver.Chrome(executable_path="../driver/chromedriver.exe")
    # driver.maximize_window()
    wangyi = WangyiProduces_Ops(driver)
    wangyi.goto_productpage()
    # wangyi.scroll_to_target_ele()
    wangyi.hold_on_langren_img()
    wangyi.goto_download_langren()
    # time.sleep(10)
    # driver.quit()


