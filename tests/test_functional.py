import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

BASE_URL = os.getenv("BASE_URL", "http://localhost/DamnCRUD-uas2026")
USERNAME = os.getenv("APP_USER", "admin")
PASSWORD = os.getenv("APP_PASS", "nimda666!")
WAIT_SECONDS = int(os.getenv("WAIT_SECONDS", "10"))
HEADLESS = os.getenv("HEADLESS", "1") == "1"


def unique_name():
    return f"AutoTest-{uuid.uuid4().hex[:8]}"


def make_driver():
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)
    driver.set_window_size(1280, 800)
    return driver


def wait_for(driver, condition):
    return WebDriverWait(driver, WAIT_SECONDS).until(condition)


def login(driver):
    driver.get(f"{BASE_URL}/login.php")
    driver.find_element(By.ID, "inputUsername").send_keys(USERNAME)
    driver.find_element(By.ID, "inputPassword").send_keys(PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait_for(driver, EC.visibility_of_element_located((By.CSS_SELECTOR, "h2")))


def open_dashboard(driver):
    driver.get(f"{BASE_URL}/index.php")
    wait_for(driver, EC.presence_of_element_located((By.ID, "employee")))


def apply_search_filter(driver, name):
    inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='search']")
    if inputs:
        search = inputs[0]
        search.clear()
        search.send_keys(name)


def find_row_by_name(driver, name):
    apply_search_filter(driver, name)
    row_xpath = f"//table[@id='employee']//tbody//tr[td[normalize-space()='{name}']]"
    return wait_for(driver, EC.presence_of_element_located((By.XPATH, row_xpath)))


def row_exists(driver, name):
    row_xpath = f"//table[@id='employee']//tbody//tr[td[normalize-space()='{name}']]"
    return len(driver.find_elements(By.XPATH, row_xpath)) > 0


def create_contact(driver, name):
    driver.get(f"{BASE_URL}/create.php")
    driver.find_element(By.ID, "name").send_keys(name)
    driver.find_element(By.ID, "email").send_keys("autotest@example.com")
    driver.find_element(By.ID, "phone").send_keys("081234567890")
    driver.find_element(By.ID, "title").send_keys("QA")
    driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()
    wait_for(driver, EC.presence_of_element_located((By.ID, "employee")))


def delete_contact_by_name(driver, name):
    open_dashboard(driver)
    row = find_row_by_name(driver, name)
    row.find_element(By.XPATH, ".//a[contains(@href,'delete.php')]").click()
    wait_for(driver, EC.alert_is_present())
    driver.switch_to.alert.accept()
    wait_for(driver, EC.presence_of_element_located((By.ID, "employee")))


@pytest.fixture
def driver():
    driver = make_driver()
    yield driver
    driver.quit()


@pytest.fixture
def logged_in_driver(driver):
    login(driver)
    return driver


def test_01_dashboard_visible(logged_in_driver):
    open_dashboard(logged_in_driver)
    greeting = logged_in_driver.find_element(By.CSS_SELECTOR, "h2").text
    assert "Howdy, damn admin" in greeting
    rows = logged_in_driver.find_elements(By.CSS_SELECTOR, "#employee tbody tr")
    assert len(rows) > 0


def test_02_create_contact(logged_in_driver):
    name = unique_name()
    create_contact(logged_in_driver, name)
    open_dashboard(logged_in_driver)
    row = find_row_by_name(logged_in_driver, name)
    assert "autotest@example.com" in row.text
    delete_contact_by_name(logged_in_driver, name)


def test_03_update_contact(logged_in_driver):
    name = unique_name()
    create_contact(logged_in_driver, name)

    open_dashboard(logged_in_driver)
    row = find_row_by_name(logged_in_driver, name)
    row.find_element(By.XPATH, ".//a[contains(@href,'update.php')]").click()

    phone = logged_in_driver.find_element(By.ID, "phone")
    phone.clear()
    phone.send_keys("089900112233")

    title = logged_in_driver.find_element(By.ID, "title")
    title.clear()
    title.send_keys("Senior QA")

    logged_in_driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()

    open_dashboard(logged_in_driver)
    row = find_row_by_name(logged_in_driver, name)
    assert "089900112233" in row.text
    assert "Senior QA" in row.text

    delete_contact_by_name(logged_in_driver, name)


def test_04_delete_contact(logged_in_driver):
    name = unique_name()
    create_contact(logged_in_driver, name)
    delete_contact_by_name(logged_in_driver, name)

    open_dashboard(logged_in_driver)
    apply_search_filter(logged_in_driver, name)
    wait_for(logged_in_driver, lambda d: not row_exists(d, name))


def test_05_upload_profile_image(logged_in_driver):
    logged_in_driver.get(f"{BASE_URL}/profil.php")
    jpg_path = os.path.abspath(os.path.join(os.getcwd(), "image", "profile.jpg"))

    file_input = logged_in_driver.find_element(By.ID, "formFile")
    file_input.send_keys(jpg_path)

    logged_in_driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait_for(logged_in_driver, EC.visibility_of_element_located((By.CSS_SELECTOR, "img[src='image/profile.jpg']")))
    page_text = logged_in_driver.page_source
    assert "Ekstensi tidak diijinkan" not in page_text
