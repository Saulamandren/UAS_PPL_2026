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
        self.run_id = time.strftime("%Y%m%d-%H%M%S")
        self.step_index = 0
        self.screenshots_dir = os.path.join(
            os.getcwd(),
            "screenshots",
            f"{self._testMethodName}_{self.run_id}",
        )
        os.makedirs(self.screenshots_dir, exist_ok=True)
        options = Options()
        # options.add_argument("--headless=new")  # aktifkan jika ingin headless
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_size(1280, 800)
        self.wait = WebDriverWait(self.driver, 10)
        self.login()

    def tearDown(self):
        self.driver.quit()

    def snap(self, label):
        self.step_index += 1
        safe_label = "".join(
            c if c.isalnum() or c in "-_" else "_" for c in label
        ).strip("_")
        filename = f"{self.step_index:02d}_{safe_label}.png"
        path = os.path.join(self.screenshots_dir, filename)
        self.driver.save_screenshot(path)

    def login(self):
        self.driver.get(f"{BASE_URL}/login.php")
        self.snap("login_page")
        self.driver.find_element(By.ID, "inputUsername").send_keys(USERNAME)
        self.driver.find_element(By.ID, "inputPassword").send_keys(PASSWORD)
        self.snap("login_filled")
        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "h2")))
        self.snap("login_success")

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
        self.snap("dashboard_loaded")
        greeting = self.driver.find_element(By.CSS_SELECTOR, "h2").text
        self.assertIn("Howdy, damn admin", greeting)
        self.snap("dashboard_greeting_ok")
        rows = self.driver.find_elements(By.CSS_SELECTOR, "#employee tbody tr")
        self.assertGreater(len(rows), 0)
        self.snap("dashboard_rows_ok")

    def test_02_create_contact(self):
        self.driver.get(f"{BASE_URL}/create.php")
        self.snap("create_page")
        self.driver.find_element(By.ID, "name").send_keys(self.__class__.created_name)
        self.driver.find_element(By.ID, "email").send_keys("autotest@example.com")
        self.driver.find_element(By.ID, "phone").send_keys("081234567890")
        self.driver.find_element(By.ID, "title").send_keys("QA")
        self.snap("create_form_filled")
        self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()
        self.snap("create_submitted")

        self.open_dashboard()
        self.snap("dashboard_after_create")
        row = self.find_row_by_name(self.__class__.created_name)
        self.assertIn("autotest@example.com", row.text)
        self.snap("create_verified")

    def test_03_update_contact(self):
        self.open_dashboard()
        self.snap("dashboard_before_update")
        row = self.find_row_by_name(self.__class__.created_name)
        row.find_element(By.XPATH, ".//a[contains(@href,'update.php')]").click()
        self.snap("update_page")

        phone = self.driver.find_element(By.ID, "phone")
        phone.clear()
        phone.send_keys("089900112233")

        title = self.driver.find_element(By.ID, "title")
        title.clear()
        title.send_keys("Senior QA")
        self.snap("update_form_filled")

        self.driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()
        self.snap("update_submitted")

        self.open_dashboard()
        self.snap("dashboard_after_update")
        row = self.find_row_by_name(self.__class__.created_name)
        self.assertIn("089900112233", row.text)
        self.assertIn("Senior QA", row.text)
        self.snap("update_verified")

    def test_04_delete_contact(self):
        self.open_dashboard()
        self.snap("dashboard_before_delete")
        row = self.find_row_by_name(self.__class__.created_name)
        self.snap("delete_row_found")
        row.find_element(By.XPATH, ".//a[contains(@href,'delete.php')]").click()
        self.wait.until(EC.alert_is_present())
        self.driver.switch_to.alert.accept()
        self.snap("delete_confirmed")

        self.open_dashboard()
        self.snap("dashboard_after_delete")
        search = self.driver.find_element(By.CSS_SELECTOR, "input[type='search']")
        search.clear()
        search.send_keys(self.__class__.created_name)
        self.snap("delete_search_applied")

        no_data = self.wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//table[@id='employee']//td[contains(.,'No matching records found')]")
            )
        )
        self.assertTrue(no_data.is_displayed())
        self.snap("delete_verified")

    def test_05_upload_profile_image(self):
        self.driver.get(f"{BASE_URL}/profil.php")
        self.snap("profile_page")
        jpg_path = os.path.abspath(os.path.join(os.getcwd(), "image", "profile.jpg"))

        file_input = self.driver.find_element(By.ID, "formFile")
        file_input.send_keys(jpg_path)
        self.snap("profile_file_selected")

        self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        self.snap("profile_upload_submitted")

        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "img[src='image/profile.jpg']")))
        page_text = self.driver.page_source
        self.assertNotIn("Ekstensi tidak diijinkan", page_text)
        self.snap("profile_upload_verified")


if __name__ == "__main__":
    unittest.main()
