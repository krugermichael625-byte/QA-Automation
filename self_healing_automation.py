"""
Self-Healing Automation Framework using Python
Implements intelligent recovery, dynamic locator healing, and adaptive test strategies
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException, 
    TimeoutException,
    StaleElementReferenceException,
    ElementClickInterceptedException
)
import json
import time
import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import hashlib
from difflib import SequenceMatcher

# =============================================================================
# PART 1: INTELLIGENT ELEMENT LOCATOR WITH HEALING
# =============================================================================

class SelfHealingLocator:
    """Self-healing element locator that adapts to UI changes"""
    
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.locator_history = {}
        self.healing_log = []
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def find_element(self, primary_locator: Tuple[str, str], 
                     backup_locators: List[Tuple[str, str]] = None,
                     element_context: Dict = None) -> Optional[webdriver.remote.webelement.WebElement]:
        """
        Find element with self-healing capability
        
        Args:
            primary_locator: Primary locator tuple (By.ID, "element-id")
            backup_locators: List of backup locators
            element_context: Context info like text, attributes, position
        """
        locator_key = self._generate_locator_key(primary_locator)
        
        # Try primary locator first
        try:
            element = self._find_with_wait(primary_locator)
            if element and self._validate_element(element, element_context):
                self._update_success(locator_key, primary_locator)
                return element
        except Exception as e:
            self.logger.warning(f"Primary locator failed: {e}")
        
        # Try healing with backup locators
        if backup_locators:
            healed_element = self._try_backup_locators(backup_locators, element_context)
            if healed_element:
                self._log_healing(primary_locator, backup_locators, "backup_locator")
                return healed_element
        
        # Try intelligent healing
        healed_element = self._intelligent_healing(primary_locator, element_context)
        if healed_element:
            return healed_element
        
        # Last resort: visual/AI-based healing
        healed_element = self._advanced_healing(element_context)
        if healed_element:
            return healed_element
        
        self.logger.error(f"Failed to find element with all strategies")
        return None
    
    def _find_with_wait(self, locator: Tuple[str, str]):
        """Find element with explicit wait"""
        try:
            return self.wait.until(EC.presence_of_element_located(locator))
        except TimeoutException:
            return None
    
    def _validate_element(self, element, context: Dict) -> bool:
        """Validate if found element matches expected context"""
        if not context:
            return True
        
        try:
            # Validate by text
            if "text" in context:
                if context["text"].lower() in element.text.lower():
                    return True
            
            # Validate by attributes
            if "attributes" in context:
                for attr, value in context["attributes"].items():
                    if element.get_attribute(attr) == value:
                        return True
            
            # Validate by tag name
            if "tag_name" in context:
                if element.tag_name == context["tag_name"]:
                    return True
            
            return True  # If no context provided, consider valid
        except:
            return False
    
    def _try_backup_locators(self, backup_locators: List[Tuple[str, str]], 
                            context: Dict) -> Optional[webdriver.remote.webelement.WebElement]:
        """Try backup locators in sequence"""
        for locator in backup_locators:
            try:
                element = self._find_with_wait(locator)
                if element and self._validate_element(element, context):
                    self.logger.info(f"Healed using backup locator: {locator}")
                    return element
            except:
                continue
        return None
    
    def _intelligent_healing(self, failed_locator: Tuple[str, str], 
                           context: Dict) -> Optional[webdriver.remote.webelement.WebElement]:
        """Intelligent healing using multiple strategies"""
        by_type, value = failed_locator
        
        # Strategy 1: Find similar elements by partial match
        if by_type == By.ID:
            similar = self._find_similar_by_id(value)
            if similar and self._validate_element(similar, context):
                self.logger.info(f"Healed using similar ID")
                self._log_healing(failed_locator, (By.ID, similar.get_attribute("id")), "similar_id")
                return similar
        
        # Strategy 2: Find by text content
        if context and "text" in context:
            element = self._find_by_text(context["text"])
            if element:
                self.logger.info(f"Healed using text content")
                self._log_healing(failed_locator, "text_based", "text_healing")
                return element
        
        # Strategy 3: Find by position/hierarchy
        if context and "position" in context:
            element = self._find_by_position(context["position"])
            if element:
                self.logger.info(f"Healed using position")
                self._log_healing(failed_locator, "position_based", "position_healing")
                return element
        
        # Strategy 4: Find by visual characteristics
        if context and "visual" in context:
            element = self._find_by_visual(context["visual"])
            if element:
                self.logger.info(f"Healed using visual matching")
                return element
        
        return None
    
    def _find_similar_by_id(self, original_id: str):
        """Find element with similar ID (fuzzy matching)"""
        try:
            all_elements = self.driver.find_elements(By.XPATH, "//*[@id]")
            best_match = None
            best_ratio = 0
            
            for element in all_elements:
                element_id = element.get_attribute("id")
                ratio = SequenceMatcher(None, original_id, element_id).ratio()
                
                if ratio > best_ratio and ratio > 0.6:  # 60% similarity threshold
                    best_ratio = ratio
                    best_match = element
            
            return best_match
        except:
            return None
    
    def _find_by_text(self, text: str):
        """Find element by text content"""
        try:
            xpath = f"//*[contains(text(), '{text}')]"
            return self.driver.find_element(By.XPATH, xpath)
        except:
            # Try partial text match
            try:
                words = text.split()[:3]  # First 3 words
                for word in words:
                    xpath = f"//*[contains(text(), '{word}')]"
                    element = self.driver.find_element(By.XPATH, xpath)
                    if element:
                        return element
            except:
                pass
        return None
    
    def _find_by_position(self, position: Dict):
        """Find element by DOM position"""
        try:
            # Find by nth child of parent
            if "parent_tag" in position and "child_index" in position:
                xpath = f"//{position['parent_tag']}/*[{position['child_index']}]"
                return self.driver.find_element(By.XPATH, xpath)
        except:
            return None
    
    def _find_by_visual(self, visual_props: Dict):
        """Find element by visual characteristics"""
        try:
            # Find by class that might indicate visual style
            if "class_pattern" in visual_props:
                elements = self.driver.find_elements(By.XPATH, f"//*[contains(@class, '{visual_props['class_pattern']}')]")
                return elements[0] if elements else None
        except:
            return None
    
    def _advanced_healing(self, context: Dict):
        """Advanced healing using AI/ML or image recognition"""
        # This would integrate with AI/ML models or image recognition
        # If none needed, for now, return None as placeholder
        self.logger.info("Advanced healing not implemented yet")
        return None
    
    def _generate_locator_key(self, locator: Tuple[str, str]) -> str:
        """Generate unique key for locator"""
        return hashlib.md5(f"{locator[0]}_{locator[1]}".encode()).hexdigest()
    
    def _update_success(self, key: str, locator: Tuple[str, str]):
        """Update successful locator usage"""
        if key not in self.locator_history:
            self.locator_history[key] = {
                "locator": locator,
                "success_count": 0,
                "last_success": None
            }
        
        self.locator_history[key]["success_count"] += 1
        self.locator_history[key]["last_success"] = datetime.now()
    
    def _log_healing(self, original: Tuple[str, str], healed, strategy: str):
        """Log healing event"""
        healing_event = {
            "timestamp": datetime.now().isoformat(),
            "original_locator": original,
            "healed_locator": healed,
            "strategy": strategy
        }
        self.healing_log.append(healing_event)
        self.logger.info(f"Healing event logged: {strategy}")
    
    def get_healing_report(self) -> Dict:
        """Get report of all healing events"""
        return {
            "total_healings": len(self.healing_log),
            "events": self.healing_log,
            "locator_health": self.locator_history
        }
    
    def save_healing_data(self, filename: str = "healing_data.json"):
        """Save healing data for future use"""
        data = {
            "healing_log": self.healing_log,
            "locator_history": {
                k: {
                    "locator": v["locator"],
                    "success_count": v["success_count"],
                    "last_success": v["last_success"].isoformat() if v["last_success"] else None
                }
                for k, v in self.locator_history.items()
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)


# =============================================================================
# PART 2: SELF-HEALING TEST ACTIONS
# =============================================================================

class SelfHealingActions:
    """Self-healing actions that adapt to failures"""
    
    def __init__(self, driver, locator_service: SelfHealingLocator):
        self.driver = driver
        self.locator = locator_service
        self.logger = logging.getLogger(__name__)
    
    def click(self, locator: Tuple[str, str], backup_locators: List = None, 
              context: Dict = None, max_retries: int = 3):
        """Self-healing click action"""
        for attempt in range(max_retries):
            try:
                element = self.locator.find_element(locator, backup_locators, context)
                
                if not element:
                    self.logger.error(f"Element not found for click")
                    continue
                
                # Try standard click
                try:
                    element.click()
                    self.logger.info(f"Click successful on attempt {attempt + 1}")
                    return True
                except ElementClickInterceptedException:
                    # Healing: Try JavaScript click
                    self.logger.info("Standard click failed, trying JS click")
                    self.driver.execute_script("arguments[0].click();", element)
                    return True
                except StaleElementReferenceException:
                    # Healing: Re-find element
                    self.logger.info("Stale element, re-finding")
                    time.sleep(0.5)
                    continue
                
            except Exception as e:
                self.logger.warning(f"Click attempt {attempt + 1} failed: {e}")
                time.sleep(1)
        
        return False
    
    def send_keys(self, locator: Tuple[str, str], text: str, 
                  backup_locators: List = None, context: Dict = None, 
                  max_retries: int = 3):
        """Self-healing text input action"""
        for attempt in range(max_retries):
            try:
                element = self.locator.find_element(locator, backup_locators, context)
                
                if not element:
                    continue
                
                # Clear before typing (with healing)
                try:
                    element.clear()
                except:
                    # Healing: Use JavaScript to clear
                    self.driver.execute_script("arguments[0].value = '';", element)
                
                # Send keys
                element.send_keys(text)
                
                # Verify input
                actual_value = element.get_attribute("value")
                if actual_value == text:
                    self.logger.info(f"Send keys successful on attempt {attempt + 1}")
                    return True
                else:
                    # Healing: Retry input
                    self.logger.warning("Input verification failed, retrying")
                    continue
                
            except Exception as e:
                self.logger.warning(f"Send keys attempt {attempt + 1} failed: {e}")
                time.sleep(1)
        
        return False
    
    def wait_for_element(self, locator: Tuple[str, str], 
                        backup_locators: List = None,
                        context: Dict = None,
                        timeout: int = 10,
                        adaptive: bool = True):
        """Wait for element with adaptive timeout"""
        start_time = time.time()
        current_timeout = timeout
        
        while time.time() - start_time < timeout:
            element = self.locator.find_element(locator, backup_locators, context)
            
            if element:
                return element
            
            # Adaptive healing: Increase timeout if page is loading
            if adaptive:
                page_state = self.driver.execute_script("return document.readyState")
                if page_state != "complete":
                    self.logger.info("Page still loading, extending timeout")
                    current_timeout += 5
            
            time.sleep(0.5)
        
        return None
    
    def get_text(self, locator: Tuple[str, str], backup_locators: List = None,
                 context: Dict = None) -> Optional[str]:
        """Get text with healing"""
        element = self.locator.find_element(locator, backup_locators, context)
        
        if element:
            try:
                return element.text
            except:
                # Healing: Use JavaScript to get text
                return self.driver.execute_script("return arguments[0].textContent;", element)
        
        return None


# =============================================================================
# PART 3: SELF-HEALING PAGE OBJECT
# =============================================================================

class SelfHealingPage:
    """Base page object with self-healing capabilities"""
    
    def __init__(self, driver):
        self.driver = driver
        self.locator_service = SelfHealingLocator(driver)
        self.actions = SelfHealingActions(driver, self.locator_service)
        self.logger = logging.getLogger(__name__)
    
    def find_element_smart(self, primary_locator, **kwargs):
        """Smart element finding with context"""
        return self.locator_service.find_element(primary_locator, **kwargs)
    
    def click_smart(self, primary_locator, **kwargs):
        """Smart clicking with healing"""
        return self.actions.click(primary_locator, **kwargs)
    
    def type_smart(self, primary_locator, text, **kwargs):
        """Smart typing with healing"""
        return self.actions.send_keys(primary_locator, text, **kwargs)
    
    def get_healing_report(self):
        """Get healing report for this page"""
        return self.locator_service.get_healing_report()


class LoginPage(SelfHealingPage):
    """Example: Login page with self-healing"""
    
    def __init__(self, driver):
        super().__init__(driver)
        
        # Define locators with backups
        self.username_locators = {
            "primary": (By.ID, "username"),
            "backup": [
                (By.NAME, "username"),
                (By.CSS_SELECTOR, "input[type='text']"),
                (By.XPATH, "//input[@placeholder='Username']")
            ],
            "context": {
                "text": "Username",
                "attributes": {"type": "text"},
                "tag_name": "input"
            }
        }
        
        self.password_locators = {
            "primary": (By.ID, "password"),
            "backup": [
                (By.NAME, "password"),
                (By.CSS_SELECTOR, "input[type='password']"),
                (By.XPATH, "//input[@placeholder='Password']")
            ],
            "context": {
                "text": "Password",
                "attributes": {"type": "password"},
                "tag_name": "input"
            }
        }
        
        self.submit_locators = {
            "primary": (By.ID, "submit"),
            "backup": [
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.XPATH, "//button[contains(text(), 'Login')]"),
                (By.XPATH, "//input[@type='submit']")
            ],
            "context": {
                "text": "Login",
                "tag_name": "button"
            }
        }
    
    def login(self, username: str, password: str) -> bool:
        """Perform login with self-healing"""
        # Enter username
        success = self.type_smart(
            self.username_locators["primary"],
            username,
            backup_locators=self.username_locators["backup"],
            context=self.username_locators["context"]
        )
        
        if not success:
            self.logger.error("Failed to enter username")
            return False
        
        # Enter password
        success = self.type_smart(
            self.password_locators["primary"],
            password,
            backup_locators=self.password_locators["backup"],
            context=self.password_locators["context"]
        )
        
        if not success:
            self.logger.error("Failed to enter password")
            return False
        
        # Click submit
        success = self.click_smart(
            self.submit_locators["primary"],
            backup_locators=self.submit_locators["backup"],
            context=self.submit_locators["context"]
        )
        
        return success


# =============================================================================
# PART 4: SELF-HEALING TEST FRAMEWORK
# =============================================================================

class SelfHealingTest:
    """Base test class with self-healing capabilities"""
    
    def __init__(self):
        self.driver = None
        self.logger = logging.getLogger(__name__)
        self.test_results = []
        self.healing_enabled = True
    
    def setup(self):
        """Setup with automatic recovery"""
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                self.driver = webdriver.Chrome()
                self.driver.maximize_window()
                self.driver.implicitly_wait(10)
                self.logger.info("Driver setup successful")
                return True
            except Exception as e:
                self.logger.warning(f"Setup attempt {attempt + 1} failed: {e}")
                
                if attempt < max_attempts - 1:
                    # Healing: Try different browser
                    try:
                        self.driver = webdriver.Firefox()
                        self.driver.maximize_window()
                        self.logger.info("Switched to Firefox driver")
                        return True
                    except:
                        time.sleep(2)
        
        return False
    
    def teardown(self):
        """Teardown with safe cleanup"""
        try:
            if self.driver:
                self.driver.quit()
        except Exception as e:
            self.logger.warning(f"Teardown warning: {e}")
            # Force kill if needed
            try:
                self.driver.close()
            except:
                pass
    
    def run_with_healing(self, test_func, *args, **kwargs):
        """Run test with automatic healing and retry"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                result = test_func(*args, **kwargs)
                self._log_result(test_func.__name__, "PASS", attempt + 1)
                return result
            except Exception as e:
                self.logger.error(f"Test attempt {attempt + 1} failed: {e}")
                
                if attempt < max_retries - 1 and self.healing_enabled:
                    # Healing strategies
                    self._attempt_healing(e)
                    time.sleep(2)
                else:
                    self._log_result(test_func.__name__, "FAIL", attempt + 1, str(e))
                    raise
    
    def _attempt_healing(self, error: Exception):
        """Attempt to heal from error"""
        error_type = type(error).__name__
        
        if "Timeout" in error_type:
            self.logger.info("Healing: Refreshing page")
            self.driver.refresh()
            time.sleep(2)
        
        elif "NoSuchElement" in error_type:
            self.logger.info("Healing: Waiting for page load")
            self._wait_for_page_load()
        
        elif "StaleElement" in error_type:
            self.logger.info("Healing: Page state changed, retrying")
            time.sleep(1)
        
        else:
            self.logger.info(f"Healing: Generic recovery for {error_type}")
            self.driver.refresh()
            time.sleep(2)
    
    def _wait_for_page_load(self):
        """Wait for page to fully load"""
        try:
            WebDriverWait(self.driver, 10).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        except:
            pass
    
    def _log_result(self, test_name: str, status: str, attempts: int, error: str = None):
        """Log test result"""
        result = {
            "test": test_name,
            "status": status,
            "attempts": attempts,
            "timestamp": datetime.now().isoformat()
        }
        
        if error:
            result["error"] = error
        
        self.test_results.append(result)
    
    def get_test_report(self):
        """Generate test report with healing statistics"""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["status"] == "PASS")
        failed = total - passed
        healed = sum(1 for r in self.test_results if r.get("attempts", 1) > 1)
        
        return {
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "healed": healed,
                "healing_rate": f"{(healed/total*100):.2f}%" if total > 0 else "0%"
            },
            "results": self.test_results
        }


# =============================================================================
# PART 5: COMPLETE EXAMPLE TEST
# =============================================================================

class ExampleSelfHealingTest(SelfHealingTest):
    """Complete example of self-healing test"""
    
    def test_login_flow(self):
        """Test login with self-healing"""
        # Setup
        if not self.setup():
            raise Exception("Setup failed")
        
        try:
            # Navigate
            self.driver.get("https://example.com/login")
            
            # Create page object
            login_page = LoginPage(self.driver)
            
            # Perform login
            success = login_page.login("testuser", "testpass")
            
            if success:
                self.logger.info("Login successful")
                
                # Get healing report
                report = login_page.get_healing_report()
                self.logger.info(f"Healing events: {report['total_healings']}")
                
                # Save healing data
                login_page.locator_service.save_healing_data()
            
            return success
            
        finally:
            self.teardown()


# =============================================================================
# PART 6: USAGE EXAMPLE
# =============================================================================

if __name__ == "__main__":
    """
    Setup:
    pip install selenium
    
    Run:
    python self_healing_automation.py
    """
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create test instance
    test = ExampleSelfHealingTest()
    
    # Run test with automatic healing
    try:
        result = test.run_with_healing(test.test_login_flow)
        
        # Print report
        report = test.get_test_report()
        print("\n" + "="*50)
        print("SELF-HEALING TEST REPORT")
        print("="*50)
        print(json.dumps(report, indent=2))
        
    except Exception as e:
        print(f"Test failed: {e}")
    
    """
    Notes for when using:
    
    Key Features of Self-Healing:
    
    1. Multiple Locator Strategies
       - Primary locator with backups
       - Fuzzy matching for similar elements
       - Text-based healing
       - Position-based healing
    
    2. Intelligent Recovery
       - Automatic retry with different strategies
       - Dynamic timeout adjustment
       - Browser switching on failure
       - Page refresh recovery
    
    3. Context-Aware Healing
       - Validates elements by text, attributes, position
       - Uses visual characteristics
       - Maintains element history
    
    4. Comprehensive Logging
       - Tracks all healing events
       - Generates detailed reports
       - Saves healing data for analysis
    
    5. Adaptive Actions
       - Automatic fallback to JS click
       - Stale element recovery
       - Input verification and retry
    """