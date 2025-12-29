"""
Desktop Application Automation Examples
Includes pywinauto, PyAutoGUI, and Appium examples
"""

# =============================================================================
# PART 1: PYWINAUTO - WINDOWS DESKTOP APPLICATION AUTOMATION
# =============================================================================

from pywinauto.application import Application
from pywinauto import Desktop, timings
from pywinauto.keyboard import send_keys
import time
import unittest


class PyWinAutoBasicExamples:
    """Basic pywinauto examples for Windows applications"""
    
    def example_notepad_automation(self):
        """Automate Windows Notepad"""
        # Start application
        app = Application(backend="uia").start("notepad.exe")
        
        # Connect to the main window
        notepad = app.UntitledNotepad
        
        # Type text into the edit control
        notepad.Edit.type_keys("Hello from automation!{ENTER}")
        notepad.Edit.type_keys("This is line 2", with_spaces=True)
        
        # Use menu to open dialog
        notepad.menu_select("File->Save As")
        
        # Wait for Save As dialog
        save_as = app.SaveAs
        
        # Enter filename
        save_as.FileNameCombo.type_keys("test_file.txt")
        
        # Click Save button
        save_as.Save.click()
        
        # Close application
        notepad.menu_select("File->Exit")
        
        # Handle "Do you want to save?" dialog if it appears
        try:
            app.Notepad.DontSave.click()
        except:
            pass
    
    def example_calculator_automation(self):
        """Automate Windows Calculator"""
        # Start Calculator
        app = Application(backend="uia").start("calc.exe")
        
        # Wait for calculator to be ready
        calc = app.ApplicationFrameWindow
        calc.wait('visible')
        
        # Perform calculation: 5 + 3 = 8
        calc.Button5.click()
        calc.ButtonPlus.click()
        calc.Button3.click()
        calc.ButtonEquals.click()
        
        # Get result
        result = calc.CalculatorResults.window_text()
        print(f"Result: {result}")
        
        # Close calculator
        calc.close()
    
    def example_connect_to_running_app(self):
        """Connect to already running application"""
        # Connect to running application by process ID
        app = Application(backend="uia").connect(process=12345)
        
        # Or connect by window title
        app = Application(backend="uia").connect(title="Application Title")
        
        # Or connect by path
        app = Application(backend="uia").connect(path="C:\\Program Files\\App\\app.exe")
        
        # Access main window
        main_window = app.window(title="Main Window")


class PyWinAutoAdvancedExamples:
    """Advanced pywinauto patterns"""
    
    def example_find_elements(self):
        """Different ways to find UI elements"""
        app = Application(backend="uia").start("notepad.exe")
        
        # By title
        window = app.window(title="Untitled - Notepad")
        
        # By class name
        edit = window.child_window(class_name="Edit")
        
        # By control ID
        button = window.child_window(auto_id="ButtonID")
        
        # By control type
        buttons = window.descendants(control_type="Button")
        
        # Using indexes
        first_button = window.child_window(class_name="Button", found_index=0)
        
        # By best match (fuzzy matching)
        window.child_window(best_match="Save")
        
        app.kill()
    
    def example_wait_for_elements(self):
        """Wait for elements to appear"""
        app = Application(backend="uia").start("notepad.exe")
        notepad = app.UntitledNotepad
        
        # Wait for window to be visible
        notepad.wait('visible', timeout=10)
        
        # Wait for window to be enabled
        notepad.wait('enabled', timeout=10)
        
        # Wait for window to be ready (visible + enabled)
        notepad.wait('ready', timeout=10)
        
        # Wait until window exists
        notepad.wait('exists', timeout=10)
        
        # Wait for specific condition
        def element_has_text(ctrl):
            return len(ctrl.window_text()) > 0
        
        notepad.Edit.wait_until(element_has_text, timeout=10)
        
        app.kill()
    
    def example_window_interactions(self):
        """Window manipulation examples"""
        app = Application(backend="uia").start("notepad.exe")
        window = app.UntitledNotepad
        
        # Maximize window
        window.maximize()
        
        # Minimize window
        window.minimize()
        
        # Restore window
        window.restore()
        
        # Set focus
        window.set_focus()
        
        # Move window
        window.move_window(x=100, y=100)
        
        # Resize window
        window.resize(width=800, height=600)
        
        # Get window properties
        print(f"Title: {window.window_text()}")
        print(f"Visible: {window.is_visible()}")
        print(f"Enabled: {window.is_enabled()}")
        print(f"Rectangle: {window.rectangle()}")
        
        app.kill()
    
    def example_keyboard_input(self):
        """Keyboard input examples"""
        app = Application(backend="uia").start("notepad.exe")
        notepad = app.UntitledNotepad
        
        edit = notepad.Edit
        
        # Type text with special keys
        edit.type_keys("Hello World{ENTER}")
        
        # Ctrl+A (Select All)
        edit.type_keys("^a")
        
        # Ctrl+C (Copy)
        edit.type_keys("^c")
        
        # Ctrl+V (Paste)
        edit.type_keys("^v")
        
        # Alt+F (Open File menu)
        notepad.type_keys("%f")
        
        # Escape
        notepad.type_keys("{ESC}")
        
        # Function keys
        notepad.type_keys("{F5}")  # Insert date/time
        
        app.kill()
    
    def example_mouse_actions(self):
        """Mouse interaction examples"""
        app = Application(backend="uia").start("notepad.exe")
        notepad = app.UntitledNotepad
        
        edit = notepad.Edit
        
        # Single click
        edit.click()
        
        # Double click
        edit.double_click()
        
        # Right click
        edit.right_click()
        
        # Click at specific coordinates
        edit.click_input(coords=(100, 50))
        
        # Drag and drop
        # edit.drag_mouse(button='left', coords=(10, 10), to=(200, 200))
        
        app.kill()


class PyWinAutoTestCase(unittest.TestCase):
    """Test case example using pywinauto"""
    
    def setUp(self):
        """Setup before each test"""
        self.app = Application(backend="uia").start("notepad.exe")
        self.notepad = self.app.UntitledNotepad
        self.notepad.wait('ready')
    
    def tearDown(self):
        """Cleanup after each test"""
        try:
            self.notepad.menu_select("File->Exit")
            # Handle save dialog
            try:
                self.app.Notepad.DontSave.click()
            except:
                pass
        except:
            self.app.kill()
    
    def test_text_entry(self):
        """Test text entry in Notepad"""
        test_text = "Automated test text"
        
        # Enter text
        self.notepad.Edit.type_keys(test_text)
        
        # Verify text
        actual_text = self.notepad.Edit.window_text()
        self.assertIn(test_text, actual_text)
    
    def test_save_functionality(self):
        """Test save functionality"""
        # Type some text
        self.notepad.Edit.type_keys("Test content")
        
        # Open Save As dialog
        self.notepad.menu_select("File->Save As")
        
        # Wait for Save As dialog
        save_as = self.app.SaveAs
        save_as.wait('ready')
        
        # Verify dialog is visible
        self.assertTrue(save_as.is_visible())
        
        # Cancel (don't actually save)
        save_as.Cancel.click()


# =============================================================================
# PART 2: PYAUTOGUI - CROSS-PLATFORM GUI AUTOMATION
# =============================================================================

import pyautogui
import os
from PIL import ImageGrab


class PyAutoGUIExamples:
    """PyAutoGUI examples for cross-platform automation"""
    
    def __init__(self):
        # Safety feature: move mouse to corner to abort
        pyautogui.FAILSAFE = True
        # Add delay between actions
        pyautogui.PAUSE = 0.5
    
    def example_mouse_control(self):
        """Mouse control examples"""
        # Get screen size
        screen_width, screen_height = pyautogui.size()
        print(f"Screen: {screen_width}x{screen_height}")
        
        # Get current mouse position
        x, y = pyautogui.position()
        print(f"Mouse at: {x}, {y}")
        
        # Move mouse to position
        pyautogui.moveTo(100, 100, duration=1)
        
        # Move mouse relative to current position
        pyautogui.move(50, 50, duration=0.5)
        
        # Click at current position
        pyautogui.click()
        
        # Click at specific position
        pyautogui.click(x=200, y=200)
        
        # Double click
        pyautogui.doubleClick()
        
        # Right click
        pyautogui.rightClick()
        
        # Click and drag
        pyautogui.click(100, 100)
        pyautogui.drag(200, 0, duration=1)  # Drag 200 pixels right
    
    def example_keyboard_control(self):
        """Keyboard control examples"""
        # Type text
        pyautogui.write('Hello from PyAutoGUI!', interval=0.1)
        
        # Press single key
        pyautogui.press('enter')
        
        # Press multiple keys
        pyautogui.press(['left', 'left', 'left'])
        
        # Hold down key
        pyautogui.keyDown('shift')
        pyautogui.press('a')
        pyautogui.keyUp('shift')
        
        # Keyboard shortcuts
        pyautogui.hotkey('ctrl', 'c')  # Copy
        pyautogui.hotkey('ctrl', 'v')  # Paste
        pyautogui.hotkey('alt', 'F4')  # Close window
    
    def example_screenshot_image_recognition(self):
        """Screenshot and image recognition"""
        # Take screenshot of entire screen
        screenshot = pyautogui.screenshot()
        screenshot.save('screenshot.png')
        
        # Take screenshot of region
        region_screenshot = pyautogui.screenshot(region=(0, 0, 300, 400))
        
        # Find image on screen
        try:
            location = pyautogui.locateOnScreen('button.png', confidence=0.9)
            if location:
                # Get center of found image
                center = pyautogui.center(location)
                pyautogui.click(center)
        except pyautogui.ImageNotFoundException:
            print("Image not found on screen")
        
        # Find all instances of image
        locations = pyautogui.locateAllOnScreen('icon.png')
        for loc in locations:
            print(f"Found at: {loc}")
    
    def example_message_boxes(self):
        """Display message boxes"""
        # Alert box
        pyautogui.alert('This is an alert', 'Alert Title')
        
        # Confirm box (OK/Cancel)
        result = pyautogui.confirm('Do you want to continue?')
        if result == 'OK':
            print("User clicked OK")
        
        # Prompt box (text input)
        response = pyautogui.prompt('Enter your name:')
        print(f"User entered: {response}")
        
        # Password prompt
        password = pyautogui.password('Enter password:')
    
    def example_automated_workflow(self):
        """Complete automated workflow example"""
        # Open Run dialog (Windows)
        pyautogui.hotkey('win', 'r')
        time.sleep(0.5)
        
        # Type notepad and press Enter
        pyautogui.write('notepad')
        pyautogui.press('enter')
        time.sleep(1)
        
        # Type some text
        pyautogui.write('This is automated text!')
        
        # Save file
        pyautogui.hotkey('ctrl', 's')
        time.sleep(0.5)
        
        # Type filename
        pyautogui.write('automated_file.txt')
        pyautogui.press('enter')
        
        # Close notepad
        pyautogui.hotkey('alt', 'F4')


class PyAutoGUITestCase(unittest.TestCase):
    """Test case using PyAutoGUI"""
    
    def setUp(self):
        """Setup before each test"""
        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True
    
    def test_calculator_operation(self):
        """Test calculator using PyAutoGUI (Windows)"""
        # Open calculator
        pyautogui.hotkey('win', 'r')
        time.sleep(0.3)
        pyautogui.write('calc')
        pyautogui.press('enter')
        time.sleep(1)
        
        # Perform calculation
        pyautogui.write('5+3=')
        time.sleep(0.5)
        
        # Take screenshot to verify
        screenshot = pyautogui.screenshot()
        
        # Close calculator
        pyautogui.hotkey('alt', 'F4')


# =============================================================================
# PART 3: APPIUM - MOBILE AND DESKTOP APP AUTOMATION
# =============================================================================

from appium import webdriver as appium_webdriver
from appium.options.windows import WindowsOptions
from appium.webdriver.common.appiumby import AppiumBy


class AppiumWindowsExample:
    """Appium for Windows Desktop applications"""
    
    def setup_windows_app(self, app_path):
        """Setup Appium for Windows application"""
        options = WindowsOptions()
        options.app = app_path
        options.platform_name = "Windows"
        options.device_name = "WindowsPC"
        
        # Connect to WinAppDriver
        driver = appium_webdriver.Remote(
            command_executor='http://127.0.0.1:4723',
            options=options
        )
        
        return driver
    
    def example_notepad_with_appium(self):
        """Automate Notepad using Appium"""
        # Setup
        driver = self.setup_windows_app("C:\\Windows\\System32\\notepad.exe")
        
        try:
            # Find and interact with edit control
            edit_box = driver.find_element(AppiumBy.CLASS_NAME, "Edit")
            edit_box.send_keys("Hello from Appium!")
            
            # Use menu
            driver.find_element(AppiumBy.NAME, "File").click()
            driver.find_element(AppiumBy.NAME, "Exit").click()
            
            # Handle dialog
            dont_save = driver.find_element(AppiumBy.NAME, "Don't Save")
            dont_save.click()
            
        finally:
            driver.quit()
    
    def example_calculator_with_appium(self):
        """Automate Calculator using Appium"""
        options = WindowsOptions()
        options.app = "Microsoft.WindowsCalculator_8wekyb3d8bbwe!App"
        
        driver = appium_webdriver.Remote(
            command_executor='http://127.0.0.1:4723',
            options=options
        )
        
        try:
            # Wait for app to load
            time.sleep(2)
            
            # Perform calculation
            driver.find_element(AppiumBy.NAME, "Five").click()
            driver.find_element(AppiumBy.NAME, "Plus").click()
            driver.find_element(AppiumBy.NAME, "Three").click()
            driver.find_element(AppiumBy.NAME, "Equals").click()
            
            # Get result
            result_element = driver.find_element(AppiumBy.ACCESSIBILITY_ID, "CalculatorResults")
            result_text = result_element.text
            print(f"Result: {result_text}")
            
        finally:
            driver.quit()


class AppiumTestCase(unittest.TestCase):
    """Test case using Appium for Windows"""
    
    def setUp(self):
        """Setup Appium driver"""
        options = WindowsOptions()
        options.app = "C:\\Windows\\System32\\notepad.exe"
        
        self.driver = appium_webdriver.Remote(
            command_executor='http://127.0.0.1:4723',
            options=options
        )
    
    def tearDown(self):
        """Cleanup"""
        try:
            # Close without saving
            self.driver.find_element(AppiumBy.NAME, "File").click()
            self.driver.find_element(AppiumBy.NAME, "Exit").click()
            try:
                dont_save = self.driver.find_element(AppiumBy.NAME, "Don't Save")
                dont_save.click()
            except:
                pass
        finally:
            self.driver.quit()
    
    def test_text_input(self):
        """Test text input in Notepad"""
        edit_box = self.driver.find_element(AppiumBy.CLASS_NAME, "Edit")
        test_text = "Test automation with Appium"
        edit_box.send_keys(test_text)
        
        # Verify text was entered
        actual_text = edit_box.text
        self.assertEqual(test_text, actual_text)


# =============================================================================
# PART 4: HYBRID APPROACH - COMBINING TOOLS
# =============================================================================

class HybridAutomationExample:
    """Combine different automation tools for robust solution"""
    
    def example_robust_automation(self):
        """Use multiple tools for reliability"""
        try:
            # Try pywinauto first (most reliable for Windows)
            app = Application(backend="uia").start("notepad.exe")
            notepad = app.UntitledNotepad
            notepad.Edit.type_keys("Primary method worked!")
            app.kill()
            
        except Exception as e:
            print(f"pywinauto failed: {e}")
            
            try:
                # Fallback to PyAutoGUI
                pyautogui.hotkey('win', 'r')
                time.sleep(0.3)
                pyautogui.write('notepad')
                pyautogui.press('enter')
                time.sleep(1)
                pyautogui.write("Fallback method worked!")
                pyautogui.hotkey('alt', 'F4')
                
            except Exception as e2:
                print(f"PyAutoGUI also failed: {e2}")


# =============================================================================
# PART 5: UTILITY FUNCTIONS
# =============================================================================

class DesktopAutomationUtils:
    """Utility functions for desktop automation"""
    
    @staticmethod
    def wait_for_window(title, timeout=10):
        """Wait for window with specific title"""
        desktop = Desktop(backend="uia")
        end_time = time.time() + timeout
        
        while time.time() < end_time:
            try:
                window = desktop.window(title=title)
                if window.exists():
                    return window
            except:
                pass
            time.sleep(0.5)
        
        raise TimeoutError(f"Window '{title}' not found")
    
    @staticmethod
    def kill_process_by_name(process_name):
        """Kill process by name (Windows)"""
        os.system(f"taskkill /F /IM {process_name}")
    
    @staticmethod
    def is_app_running(app_name):
        """Check if application is running"""
        try:
            app = Application(backend="uia").connect(title_re=f".*{app_name}.*", timeout=1)
            return True
        except:
            return False
    
    @staticmethod
    def take_screenshot_on_failure(test_name):
        """Decorator to take screenshot on test failure"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    screenshot_path = f"{test_name}_{int(time.time())}.png"
                    pyautogui.screenshot(screenshot_path)
                    print(f"Screenshot saved: {screenshot_path}")
                    raise
            return wrapper
        return decorator


# =============================================================================
# RUN EXAMPLES
# =============================================================================

if __name__ == "__main__":
    """
    Setup instructions:
    
    For pywinauto:
        pip install pywinauto
    
    For PyAutoGUI:
        pip install pyautogui pillow
    
    For Appium (Windows):
        1. Install WinAppDriver from GitHub
        2. pip install Appium-Python-Client
        3. Start WinAppDriver: WinAppDriver.exe
    
    Run specific example:
        example = PyWinAutoBasicExamples()
        example.example_notepad_automation()
    
    Run tests:
        unittest.main(verbosity=2)
    """
    
    print("Desktop Automation Examples Ready!")
    print("Uncomment the example you want to run")
    
    # Example usage:
    # example = PyWinAutoBasicExamples()
    # example.example_notepad_automation()
    
    # Or run tests:
    # unittest.main(verbosity=2)