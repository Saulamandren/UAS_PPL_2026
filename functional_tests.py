import os
import time
import unittest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options


BASE_URL = os.getenv("BASE_URL", "http://localhost/DamnCRUD-uas2026")
USERNAME = os.getenv("APP_USER", "admin")
PASSWORD = os.getenv("APP_PASS", "nimda666!")


class DamnCrudFunctionalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.created_name = f"AutoTest {int(time.time())}"

    def setUp(self):
        options = Options()
        # options.add_argument("--headless=new")  # aktifkan jika ingin headless
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_size(1280, 800)
        self.wait = WebDriverWait(self.driver, 10)
        self.login()

    def tearDown(self):
        self.driver.quit()

    def login(self):
        self.driver.get(f"{BASE_URL}/login.php")
        self.driver.find_element(By.ID, "inputUsername").send_keys(USERNAME)
        self.driver.find_element(By.ID, "inputPassword").send_keys(PASSWORD)
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "h2")))

    def open_dashboard(self):
        self.driver.get(f"{BASE_URL}/index.php")
        self.wait.until(EC.visibility_of_element_located((By.ID, "employee")))

    def find_row_by_name(self, name):
        search = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
        search.clear()
        search.send_keys(name)
        row_xpath = f"//table[@id='employee']//tbody//tr[td[normalize-space()='{name}']]"
        return self.wait.until(EC.presence_of_element_located((By.XPATH, row_xpath)))

    def test_01_dashboard_visible(self):
        self.open_dashboard()
        greeting = self.driver.find_element(By.CSS_SELECTOR, "h2").text
        self.assertIn("Howdy, damn admin", greeting)
        rows = self.driver.find_elements(By.CSS_SELECTOR, "#employee tbody tr")
        self.assertGreater(len(rows), 0)

    def test_02_create_contact(self):
        self.driver.get(f"{BASE_URL}/create.php")
        self.driver.find_element(By.ID, "name").send_keys(self.__class__.created_name)
        self.driver.find_element(By.ID, "email").send_keys("autotest@example.com")
        self.driver.find_element(By.ID, "phone").send_keys("081234567890")
        self.driver.find_element(By.ID, "title").send_keys("QA")
        self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()

        self.open_dashboard()
        row = self.find_row_by_name(self.__class__.created_name)
        self.assertIn("autotest@example.com", row.text)

    def test_03_update_contact(self):
        self.open_dashboard()
        row = self.find_row_by_name(self.__class__.created_name)
        row.find_element(By.XPATH, ".//a[contains(@href,'update.php')]").click()

        phone = self.driver.find_element(By.ID, "phone")
        phone.clear()
        phone.send_keys("089900112233")

        title = self.driver.find_element(By.ID, "title")
        title.clear()
        title.send_keys("Senior QA")

        self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()

        self.open_dashboard()
        row = self.find_row_by_name(self.__class__.created_name)
        self.assertIn("089900112233", row.text)
        self.assertIn("Senior QA", row.text)

    def test_04_delete_contact(self):
        self.open_dashboard()
        row = self.find_row_by_name(self.__class__.created_name)
        row.find_element(By.XPATH, ".//a[contains(@href,'delete.php')]").click()
        self.wait.until(EC.alert_is_present())
        self.driver.switch_to.alert.accept()

        self.open_dashboard()
        search = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
        search.clear()
        search.send_keys(self.__class__.created_name)

        no_data = self.wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//table[@id='employee']//td[contains(.,'No matching records found')]")
            )
        )
        self.assertTrue(no_data.is_displayed())

    def test_05_upload_profile_image(self):
        self.driver.get(f"{BASE_URL}/profil.php")
        jpg_path = os.path.abspath(os.path.join(os.getcwd(), "image", "profile.jpg"))

        file_input = self.driver.find_element(By.ID, "formFile")
        file_input.send_keys(jpg_path)

        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "img[src='image/profile.jpg']")))
        page_text = self.driver.page_source
        self.assertNotIn("Ekstensi tidak diijinkan", page_text)


if __name__ == "__main__":
    unittest.main()
