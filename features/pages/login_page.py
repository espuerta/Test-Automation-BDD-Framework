from selenium.webdriver.common.by import By
# Fixed: Import BasePage correctly from its own file
from features.pages.base_page import BasePage


# The Login Page inherits from BasePage. This means the Login Page automatically
# gets access to functions like enter_text() and click_element() without rewriting them.
# It focuses solely on storing your login XPaths and defining user workflows.

class LoginPage(BasePage):
    # Locators mapped as tuples (By, "selector")
    USERNAME_INPUT = (By.XPATH, "//input[contains(@id, 'username')]")
    PASSWORD_INPUT = (By.XPATH, "//input[contains(@id, 'password')]")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    FLASH_MESSAGE = (By.XPATH, "//*[contains(text(), 'You logged into a secure area!')]")

    def __init__(self, driver):
        super().__init__(driver)

    def login_to_application(self, username, password):
        self.enter_text(self.USERNAME_INPUT, username)
        self.enter_text(self.PASSWORD_INPUT, password)
        self.click_element(self.LOGIN_BUTTON)

    def get_message_text(self):
        return self.get_element_text(self.FLASH_MESSAGE)