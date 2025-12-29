"""
QA Automation Examples using Selenium with Python
Includes browser and desktop testing patterns
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import unittest
import time


# =============================================================================
# PART 1: BASE TEST CLASS WITH SETUP/TEARDOWN
# =============================================================================

class BaseTest(unittest.TestCase):
    """Base test class with common setup and teardown"""
    
    def setUp(self):
        """Initialize browser before each test"""
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.implicitly_wait(10)
        self.wait = WebDriverWait(self.driver, 10)
    
    def tearDown(self):
        """Clean up after each test"""
        if self.driver:
            self.driver.quit()


# =============================================================================
# PART 2: PAGE OBJECT MODEL (POM) EXAMPLE
# =============================================================================

class LoginPage:
    """Page Object for Login functionality"""
    
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        
        # Locators
        self.username_field = (By.ID, "username")
        self.password_field = (By.ID, "password")
        self.login_button = (By.XPATH, "//button[@type='submit']")
        self.error_message = (By.CSS_SELECTOR, ".error-message")
    
    def enter_username(self, username):
        """Enter username into field"""
        element = self.wait.until(EC.visibility_of_element_located(self.username_field))
        element.clear()
        element.send_keys(username)
    
    def enter_password(self, password):
        """Enter password into field"""
        element = self.wait.until(EC.visibility_of_element_located(self.password_field))
        element.clear()
        element.send_keys(password)
    
    def click_login(self):
        """Click login button"""
        button = self.wait.until(EC.element_to_be_clickable(self.login_button))
        button.click()
    
    def login(self, username, password):
        """Complete login flow"""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
    
    def get_error_message(self):
        """Get error message text"""
        try:
            element = self.wait.until(EC.visibility_of_element_located(self.error_message))
            return element.text
        except TimeoutException:
            return None


# =============================================================================
# PART 3: COMMON WEB ELEMENT INTERACTIONS
# =============================================================================

class WebElementInteractions(BaseTest):
    """Examples of common element interactions"""
    
    def test_text_input(self):
        """Test text input operations"""
        self.driver.get("https://example.com/form")
        
        # Basic text input
        input_field = self.driver.find_element(By.NAME, "search")
        input_field.send_keys("test query")
        
        # Clear and re-enter
        input_field.clear()
        input_field.send_keys("new query")
        
        # Submit with Enter key
        input_field.send_keys(Keys.RETURN)
    
    def test_dropdown_selection(self):
        """Test dropdown selections"""
        from selenium.webdriver.support.ui import Select
        
        self.driver.get("https://example.com/form")
        
        # Select by visible text
        dropdown = Select(self.driver.find_element(By.ID, "country"))
        dropdown.select_by_visible_text("United States")
        
        # Select by value
        dropdown.select_by_value("us")
        
        # Select by index
        dropdown.select_by_index(0)
        
        # Get selected option
        selected = dropdown.first_selected_option
        print(f"Selected: {selected.text}")
    
    def test_checkbox_radio(self):
        """Test checkboxes and radio buttons"""
        self.driver.get("https://example.com/form")
        
        # Checkbox
        checkbox = self.driver.find_element(By.ID, "terms")
        if not checkbox.is_selected():
            checkbox.click()
        
        # Radio button
        radio = self.driver.find_element(By.CSS_SELECTOR, "input[value='option1']")
        radio.click()
        
        # Verify selection
        self.assertTrue(checkbox.is_selected())
        self.assertTrue(radio.is_selected())
    
    def test_button_clicks(self):
        """Test various button click methods"""
        self.driver.get("https://example.com")
        
        # Standard click
        button = self.wait.until(EC.element_to_be_clickable((By.ID, "submit-btn")))
        button.click()
        
        # JavaScript click (for hidden/overlapped elements)
        js_button = self.driver.find_element(By.ID, "js-btn")
        self.driver.execute_script("arguments[0].click();", js_button)
        
        # Action chains click
        actions = ActionChains(self.driver)
        action_button = self.driver.find_element(By.ID, "action-btn")
        actions.move_to_element(action_button).click().perform()


# =============================================================================
# PART 4: ADVANCED WAITS AND SYNCHRONIZATION
# =============================================================================

class WaitExamples(BaseTest):
    """Examples of explicit waits"""
    
    def test_wait_for_element(self):
        """Wait for element to appear"""
        self.driver.get("https://example.com/dynamic")
        
        # Wait for visibility
        element = self.wait.until(
            EC.visibility_of_element_located((By.ID, "dynamic-content"))
        )
        
        # Wait for element to be clickable
        button = self.wait.until(
            EC.element_to_be_clickable((By.ID, "action-button"))
        )
        button.click()
    
    def test_wait_for_text(self):
        """Wait for specific text to appear"""
        self.driver.get("https://example.com")
        
        # Wait for text in element
        self.wait.until(
            EC.text_to_be_present_in_element(
                (By.ID, "status"), 
                "Complete"
            )
        )
    
    def test_custom_wait(self):
        """Custom wait condition"""
        self.driver.get("https://example.com")
        
        def element_has_class(locator, class_name):
            """Custom condition to check if element has specific class"""
            def _predicate(driver):
                element = driver.find_element(*locator)
                return class_name in element.get_attribute("class")
            return _predicate
        
        # Use custom condition
        self.wait.until(
            element_has_class((By.ID, "status-indicator"), "active")
        )


# =============================================================================
# PART 5: HANDLING ALERTS, POPUPS, AND WINDOWS
# =============================================================================

class PopupHandling(BaseTest):
    """Handle alerts, popups, and multiple windows"""
    
    def test_alert_handling(self):
        """Handle JavaScript alerts"""
        self.driver.get("https://example.com/alerts")
        
        # Trigger alert
        self.driver.find_element(By.ID, "alert-btn").click()
        
        # Wait for alert and accept
        alert = self.wait.until(EC.alert_is_present())
        print(f"Alert text: {alert.text}")
        alert.accept()
        
        # For confirm dialogs
        self.driver.find_element(By.ID, "confirm-btn").click()
        confirm = self.wait.until(EC.alert_is_present())
        confirm.dismiss()  # Click Cancel
        
        # For prompt dialogs
        self.driver.find_element(By.ID, "prompt-btn").click()
        prompt = self.wait.until(EC.alert_is_present())
        prompt.send_keys("Test input")
        prompt.accept()
    
    def test_multiple_windows(self):
        """Handle multiple browser windows/tabs"""
        self.driver.get("https://example.com")
        
        # Store original window handle
        original_window = self.driver.current_window_handle
        
        # Click link that opens new window
        self.driver.find_element(By.LINK_TEXT, "Open New Window").click()
        
        # Wait for new window and switch to it
        self.wait.until(EC.number_of_windows_to_be(2))
        
        for window_handle in self.driver.window_handles:
            if window_handle != original_window:
                self.driver.switch_to.window(window_handle)
                break
        
        # Interact with new window
        print(f"New window title: {self.driver.title}")
        
        # Close new window and switch back
        self.driver.close()
        self.driver.switch_to.window(original_window)
    
    def test_iframe_handling(self):
        """Handle iframes"""
        self.driver.get("https://example.com/iframe")
        
        # Switch to iframe by index
        self.driver.switch_to.frame(0)
        
        # Or by name/id
        # self.driver.switch_to.frame("iframe-name")
        
        # Or by WebElement
        iframe = self.driver.find_element(By.TAG_NAME, "iframe")
        self.driver.switch_to.frame(iframe)
        
        # Interact with content inside iframe
        element = self.driver.find_element(By.ID, "iframe-content")
        element.click()
        
        # Switch back to main content
        self.driver.switch_to.default_content()


# =============================================================================
# PART 6: SCREENSHOT AND ERROR HANDLING
# =============================================================================

class ErrorHandling(BaseTest):
    """Error handling and screenshot capture"""
    
    def test_with_screenshot(self):
        """Take screenshot on test steps"""
        try:
            self.driver.get("https://example.com")
            
            # Take screenshot before action
            self.driver.save_screenshot("before_action.png")
            
            # Perform action
            button = self.driver.find_element(By.ID, "submit")
            button.click()
            
            # Take screenshot after action
            self.driver.save_screenshot("after_action.png")
            
        except Exception as e:
            # Take screenshot on failure
            self.driver.save_screenshot(f"error_{int(time.time())}.png")
            raise
    
    def test_element_not_found_handling(self):
        """Handle element not found gracefully"""
        self.driver.get("https://example.com")
        
        try:
            element = self.wait.until(
                EC.presence_of_element_located((By.ID, "might-not-exist"))
            )
            element.click()
        except TimeoutException:
            print("Element not found within timeout period")
            # Take alternative action
            self.driver.find_element(By.ID, "backup-button").click()


# =============================================================================
# PART 7: DATA-DRIVEN TESTING
# =============================================================================

class DataDrivenTest(BaseTest):
    """Data-driven test examples"""
    
    def test_login_with_multiple_users(self):
        """Test login with multiple credential sets"""
        test_data = [
            {"username": "user1", "password": "pass1", "expected": "Dashboard"},
            {"username": "user2", "password": "pass2", "expected": "Dashboard"},
            {"username": "invalid", "password": "wrong", "expected": "Error"},
        ]
        
        for data in test_data:
            with self.subTest(username=data["username"]):
                self.driver.get("https://example.com/login")
                
                login_page = LoginPage(self.driver)
                login_page.login(data["username"], data["password"])
                
                # Add assertions based on expected result
                if data["expected"] == "Dashboard":
                    self.assertIn("Dashboard", self.driver.title)
                else:
                    error = login_page.get_error_message()
                    self.assertIsNotNone(error)


# =============================================================================
# PART 8: ADVANCED ACTIONS
# =============================================================================

class AdvancedActions(BaseTest):
    """Advanced user interactions"""
    
    def test_hover_actions(self):
        """Test hover/mouse over actions"""
        self.driver.get("https://example.com")
        
        actions = ActionChains(self.driver)
        
        # Hover over element
        menu = self.driver.find_element(By.ID, "menu")
        actions.move_to_element(menu).perform()
        
        # Wait for submenu to appear
        submenu = self.wait.until(
            EC.visibility_of_element_located((By.ID, "submenu"))
        )
        submenu.click()
    
    def test_drag_and_drop(self):
        """Test drag and drop"""
        self.driver.get("https://example.com/dragdrop")
        
        actions = ActionChains(self.driver)
        
        source = self.driver.find_element(By.ID, "draggable")
        target = self.driver.find_element(By.ID, "droppable")
        
        # Method 1: drag_and_drop
        actions.drag_and_drop(source, target).perform()
        
        # Method 2: click_and_hold + move + release
        actions.click_and_hold(source).move_to_element(target).release().perform()
    
    def test_scroll_actions(self):
        """Test scrolling"""
        self.driver.get("https://example.com/long-page")
        
        # Scroll to element
        element = self.driver.find_element(By.ID, "bottom-section")
        self.driver.execute_script("arguments[0].scrollIntoView();", element)
        
        # Scroll by pixel amount
        self.driver.execute_script("window.scrollBy(0, 500);")
        
        # Scroll to bottom
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")


# =============================================================================
# PART 9: COMPLETE TEST SUITE EXAMPLE
# =============================================================================

class LoginTestSuite(BaseTest):
    """Complete test suite example"""
    
    def test_successful_login(self):
        """Test successful login flow"""
        self.driver.get("https://example.com/login")
        
        login_page = LoginPage(self.driver)
        login_page.login("valid_user", "valid_pass")
        
        # Verify redirect to dashboard
        self.wait.until(EC.url_contains("/dashboard"))
        self.assertIn("Dashboard", self.driver.title)
    
    def test_invalid_credentials(self):
        """Test login with invalid credentials"""
        self.driver.get("https://example.com/login")
        
        login_page = LoginPage(self.driver)
        login_page.login("invalid_user", "wrong_pass")
        
        # Verify error message
        error = login_page.get_error_message()
        self.assertIsNotNone(error)
        self.assertIn("Invalid credentials", error)
    
    def test_empty_fields(self):
        """Test login with empty fields"""
        self.driver.get("https://example.com/login")
        
        login_page = LoginPage(self.driver)
        login_page.click_login()
        
        # Verify validation messages
        error = login_page.get_error_message()
        self.assertIsNotNone(error)


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    # Run all tests
    unittest.main(verbosity=2)
    
    # Or run specific test class
    # suite = unittest.TestLoader().loadTestsFromTestCase(LoginTestSuite)
    # unittest.TextTestRunner(verbosity=2).run(suite)