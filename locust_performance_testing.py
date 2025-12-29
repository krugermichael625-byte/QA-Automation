"""
Load and Performance Testing Examples using Locust
Comprehensive examples for API, web application, and custom protocol testing
"""

from locust import HttpUser, TaskSet, task, between, events, constant, constant_pacing
from locust.contrib.fasthttp import FastHttpUser
import random
import json
import time
from datetime import datetime
import logging

# =============================================================================
# PART 1: BASIC LOAD TESTING
# =============================================================================

class BasicWebsiteUser(HttpUser):
    """Basic load test for a website"""
    
    # Wait time between tasks (simulates user think time)
    wait_time = between(1, 3)  # Random wait between 1-3 seconds
    
    @task
    def view_homepage(self):
        """Load the homepage"""
        self.client.get("/")
    
    @task(3)  # Weight of 3 - will be executed 3x more often
    def view_products(self):
        """Load products page"""
        self.client.get("/products")
    
    @task(2)
    def view_about(self):
        """Load about page"""
        self.client.get("/about")
    
    @task
    def search_products(self):
        """Search functionality"""
        search_term = random.choice(["laptop", "phone", "tablet", "headphones"])
        self.client.get(f"/search?q={search_term}")


# =============================================================================
# PART 2: API LOAD TESTING
# =============================================================================

class APILoadTest(HttpUser):
    """Load test for REST API"""
    
    wait_time = between(0.5, 2)
    
    def on_start(self):
        """Executed once per user at start - login/authentication"""
        # Authenticate and store token
        response = self.client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "testpass"
        })
        
        if response.status_code == 200:
            self.token = response.json().get("token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            self.token = None
            self.headers = {}
    
    @task(5)
    def get_users(self):
        """GET request - Retrieve users list"""
        with self.client.get(
            "/api/users",
            headers=self.headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if len(data) > 0:
                    response.success()
                else:
                    response.failure("No users returned")
            else:
                response.failure(f"Got status code {response.status_code}")
    
    @task(3)
    def get_user_by_id(self):
        """GET request with path parameter"""
        user_id = random.randint(1, 100)
        
        with self.client.get(
            f"/api/users/{user_id}",
            headers=self.headers,
            name="/api/users/[id]",  # Group similar requests in statistics
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 404:
                response.success()  # 404 is acceptable for this test
            else:
                response.failure(f"Unexpected status: {response.status_code}")
    
    @task(2)
    def create_user(self):
        """POST request - Create new user"""
        new_user = {
            "name": f"User_{random.randint(1000, 9999)}",
            "email": f"user{random.randint(1000, 9999)}@example.com",
            "age": random.randint(18, 65)
        }
        
        response = self.client.post(
            "/api/users",
            json=new_user,
            headers=self.headers,
            name="/api/users [POST]"
        )
        
        if response.status_code == 201:
            # Store created user ID for later use
            user_id = response.json().get("id")
            if not hasattr(self, 'created_users'):
                self.created_users = []
            self.created_users.append(user_id)
    
    @task(2)
    def update_user(self):
        """PUT request - Update existing user"""
        if hasattr(self, 'created_users') and self.created_users:
            user_id = random.choice(self.created_users)
            
            updated_data = {
                "name": f"Updated_User_{random.randint(1000, 9999)}",
                "email": f"updated{random.randint(1000, 9999)}@example.com"
            }
            
            self.client.put(
                f"/api/users/{user_id}",
                json=updated_data,
                headers=self.headers,
                name="/api/users/[id] [PUT]"
            )
    
    @task(1)
    def delete_user(self):
        """DELETE request"""
        if hasattr(self, 'created_users') and self.created_users:
            user_id = self.created_users.pop()
            
            self.client.delete(
                f"/api/users/{user_id}",
                headers=self.headers,
                name="/api/users/[id] [DELETE]"
            )
    
    def on_stop(self):
        """Executed when user stops - logout/cleanup"""
        if self.token:
            self.client.post("/api/auth/logout", headers=self.headers)


# =============================================================================
# PART 3: ADVANCED SCENARIOS WITH TASKSETS
# =============================================================================

class BrowsingBehavior(TaskSet):
    """TaskSet for browsing behavior"""
    
    @task(3)
    def browse_products(self):
        """Browse different product categories"""
        categories = ["electronics", "clothing", "books", "sports"]
        category = random.choice(categories)
        self.client.get(f"/category/{category}")
        
        # View random product
        product_id = random.randint(1, 100)
        self.client.get(f"/product/{product_id}")
    
    @task(1)
    def search(self):
        """Search for products"""
        search_terms = ["laptop", "shirt", "book", "ball"]
        term = random.choice(search_terms)
        self.client.get(f"/search?q={term}")


class ShoppingBehavior(TaskSet):
    """TaskSet for shopping/checkout behavior"""
    
    @task
    def add_to_cart(self):
        """Add item to cart"""
        product_id = random.randint(1, 100)
        self.client.post("/cart/add", json={
            "product_id": product_id,
            "quantity": random.randint(1, 3)
        })
    
    @task
    def view_cart(self):
        """View shopping cart"""
        self.client.get("/cart")
    
    @task
    def checkout(self):
        """Proceed to checkout"""
        self.client.post("/checkout", json={
            "payment_method": "credit_card",
            "shipping_address": "123 Test St"
        })
        
        # Exit this task set after checkout
        self.interrupt()


class EcommerceUser(HttpUser):
    """User with multiple behavior patterns"""
    
    wait_time = between(1, 5)
    
    # Define task sets with weights
    tasks = {
        BrowsingBehavior: 3,  # 75% of users browse
        ShoppingBehavior: 1   # 25% of users shop
    }


# =============================================================================
# PART 4: SEQUENTIAL TASKS (USER JOURNEY)
# =============================================================================

class UserJourneyTest(HttpUser):
    """Test complete user journey in sequence"""
    
    wait_time = between(1, 2)
    
    def on_start(self):
        """User registration/login"""
        # Register new user
        self.username = f"user_{random.randint(10000, 99999)}"
        self.client.post("/api/register", json={
            "username": self.username,
            "password": "testpass123",
            "email": f"{self.username}@example.com"
        })
        
        # Login
        response = self.client.post("/api/login", json={
            "username": self.username,
            "password": "testpass123"
        })
        self.token = response.json().get("token")
    
    @task
    def complete_user_journey(self):
        """Execute complete user journey"""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # Step 1: View homepage
        self.client.get("/", name="01_Homepage")
        
        # Step 2: Search for product
        self.client.get("/search?q=laptop", name="02_Search")
        
        # Step 3: View product details
        product_id = random.randint(1, 50)
        self.client.get(f"/product/{product_id}", name="03_ProductDetail")
        
        # Step 4: Add to cart
        response = self.client.post(
            "/cart/add",
            json={"product_id": product_id, "quantity": 1},
            headers=headers,
            name="04_AddToCart"
        )
        
        # Step 5: View cart
        self.client.get("/cart", headers=headers, name="05_ViewCart")
        
        # Step 6: Checkout
        self.client.post(
            "/checkout",
            json={"payment_method": "credit_card"},
            headers=headers,
            name="06_Checkout"
        )
        
        # Step 7: View order confirmation
        self.client.get("/order/confirmation", headers=headers, name="07_Confirmation")


# =============================================================================
# PART 5: CUSTOM METRICS AND EVENTS
# =============================================================================

class CustomMetricsUser(HttpUser):
    """User with custom metrics tracking"""
    
    wait_time = between(1, 3)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cart_items = 0
        self.total_spent = 0
    
    @task
    def add_to_cart(self):
        """Add item with custom metric tracking"""
        product_id = random.randint(1, 100)
        price = random.uniform(10, 1000)
        
        start_time = time.time()
        response = self.client.post("/cart/add", json={
            "product_id": product_id,
            "quantity": 1
        })
        response_time = int((time.time() - start_time) * 1000)
        
        if response.status_code == 200:
            self.cart_items += 1
            self.total_spent += price
            
            # Fire custom event
            events.request.fire(
                request_type="CUSTOM",
                name="cart_value",
                response_time=response_time,
                response_length=0,
                exception=None,
                context={"cart_value": self.total_spent}
            )


# Custom event listeners
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Execute at test start"""
    print(f"Load test starting at {datetime.now()}")
    logging.info("Test environment initialized")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Execute at test stop"""
    print(f"Load test finished at {datetime.now()}")
    
    # Print custom statistics
    stats = environment.stats
    print(f"\nTotal requests: {stats.total.num_requests}")
    print(f"Total failures: {stats.total.num_failures}")
    print(f"Average response time: {stats.total.avg_response_time}ms")
    print(f"RPS: {stats.total.total_rps}")


# =============================================================================
# PART 6: PERFORMANCE TESTING WITH FAST HTTP
# =============================================================================

class FastAPIUser(FastHttpUser):
    """Use FastHttpUser for better performance (more concurrent users)"""
    
    wait_time = constant(1)  # Constant 1 second wait
    
    @task
    def fast_get_request(self):
        """Fast HTTP GET request"""
        self.client.get("/api/endpoint")
    
    @task
    def fast_post_request(self):
        """Fast HTTP POST request"""
        self.client.post("/api/data", json={"key": "value"})


# =============================================================================
# PART 7: CUSTOM LOAD SHAPES
# =============================================================================

from locust import LoadTestShape

class StepLoadShape(LoadTestShape):
    """
    A load shape that increases users in steps
    
    Step 1: 10 users for 60 seconds
    Step 2: 50 users for 60 seconds
    Step 3: 100 users for 60 seconds
    """
    
    step_time = 60
    step_load = 10
    spawn_rate = 10
    time_limit = 180
    
    def tick(self):
        run_time = self.get_run_time()
        
        if run_time > self.time_limit:
            return None
        
        current_step = (run_time // self.step_time) + 1
        user_count = current_step * self.step_load
        
        return (user_count, self.spawn_rate)


class SpikeLoadShape(LoadTestShape):
    """
    Load shape with traffic spikes
    """
    
    def tick(self):
        run_time = self.get_run_time()
        
        if run_time < 60:
            return (10, 1)
        elif run_time < 120:
            return (100, 10)  # Spike
        elif run_time < 180:
            return (10, 1)  # Drop back down
        else:
            return None


class DoubleWaveLoadShape(LoadTestShape):
    """
    Creates two waves of traffic
    """
    
    def tick(self):
        run_time = self.get_run_time()
        
        if run_time < 60:
            user_count = int(run_time / 2)  # Ramp up
        elif run_time < 120:
            user_count = int((120 - run_time) / 2)  # Ramp down
        elif run_time < 180:
            user_count = int((run_time - 120) / 2)  # Ramp up again
        elif run_time < 240:
            user_count = int((240 - run_time) / 2)  # Ramp down again
        else:
            return None
        
        return (max(user_count, 1), 10)


# =============================================================================
# PART 8: DATABASE LOAD TESTING
# =============================================================================

class DatabaseLoadTest(HttpUser):
    """Load test focusing on database operations"""
    
    wait_time = between(0.5, 1.5)
    
    @task(5)
    def read_operation(self):
        """Simulate database read"""
        user_id = random.randint(1, 10000)
        with self.client.get(
            f"/api/users/{user_id}",
            name="/api/users/[id] [READ]",
            catch_response=True
        ) as response:
            # Validate response time for database reads
            if response.elapsed.total_seconds() > 0.5:
                response.failure("Read took too long")
            elif response.status_code == 200:
                response.success()
    
    @task(2)
    def write_operation(self):
        """Simulate database write"""
        data = {
            "name": f"User_{random.randint(1000, 9999)}",
            "email": f"user{random.randint(1000, 9999)}@test.com",
            "created_at": datetime.now().isoformat()
        }
        
        with self.client.post(
            "/api/users",
            json=data,
            name="/api/users [WRITE]",
            catch_response=True
        ) as response:
            # Validate response time for database writes
            if response.elapsed.total_seconds() > 1.0:
                response.failure("Write took too long")
            elif response.status_code == 201:
                response.success()
    
    @task(1)
    def complex_query(self):
        """Simulate complex database query"""
        filters = {
            "age_min": random.randint(18, 30),
            "age_max": random.randint(40, 65),
            "city": random.choice(["NYC", "LA", "Chicago", "Houston"])
        }
        
        self.client.get(
            "/api/users/search",
            params=filters,
            name="/api/users/search [COMPLEX]"
        )


# =============================================================================
# PART 9: FILE UPLOAD TESTING
# =============================================================================

class FileUploadTest(HttpUser):
    """Test file upload endpoints"""
    
    wait_time = between(2, 5)
    
    @task
    def upload_small_file(self):
        """Upload small file"""
        # Create dummy file content
        file_content = b"Test file content " * 100  # ~1.8KB
        
        files = {
            'file': ('test.txt', file_content, 'text/plain')
        }
        
        self.client.post(
            "/api/upload",
            files=files,
            name="/api/upload [small]"
        )
    
    @task
    def upload_large_file(self):
        """Upload larger file"""
        # Create dummy file content
        file_content = b"Large file content " * 10000  # ~180KB
        
        files = {
            'file': ('large_test.txt', file_content, 'text/plain')
        }
        
        with self.client.post(
            "/api/upload",
            files=files,
            name="/api/upload [large]",
            catch_response=True
        ) as response:
            if response.elapsed.total_seconds() > 5.0:
                response.failure("Upload took too long")


# =============================================================================
# PART 10: COMMAND LINE CONFIGURATION
# =============================================================================

"""
Running Locust from command line:

# Basic run with web UI
locust -f locustfile.py --host=https://example.com

# Run without web UI (headless)
locust -f locustfile.py --host=https://example.com --headless -u 100 -r 10 -t 5m

# Run specific user class
locust -f locustfile.py --host=https://example.com APILoadTest

# Run with custom load shape
locust -f locustfile.py --host=https://example.com StepLoadShape

# Save results to CSV
locust -f locustfile.py --host=https://example.com --csv=results

# Run distributed (master)
locust -f locustfile.py --host=https://example.com --master

# Run distributed (worker)
locust -f locustfile.py --host=https://example.com --worker --master-host=192.168.1.100

# Set specific users and spawn rate
locust -f locustfile.py --host=https://example.com -u 1000 -r 50

Parameters:
-u, --users: Total number of users to spawn
-r, --spawn-rate: Users to spawn per second
-t, --run-time: Test duration (e.g., 5m, 1h, 30s)
--headless: Run without web UI
--csv: Save results to CSV files
--html: Generate HTML report
--loglevel: Set log level (INFO, DEBUG, WARNING, ERROR)
--host: Target host URL
"""


# =============================================================================
# PART 11: LOCUSTFILE CONFIGURATION
# =============================================================================

# Configuration class
class LocustConfig:
    """Configuration for locust file"""
    
    # Set host from environment or default
    host = "https://api.example.com"
    
    # Default user counts
    min_users = 1
    max_users = 1000
    spawn_rate = 10
    
    # Test duration
    run_time = "5m"
    
    # Logging
    log_level = "INFO"


if __name__ == "__main__":
    """
    This is the main locustfile. 
    
    To run:
    1. Install locust: pip install locust
    2. Run command: locust -f this_file.py --host=https://your-target.com
    3. Open browser: http://localhost:8089
    4. Set number of users and spawn rate
    5. Start test
    
    For production testing:
    - Use --headless mode for CI/CD integration
    - Run distributed mode for high load
    - Monitor system resources
    - Set appropriate timeouts
    - Use custom load shapes for realistic traffic
    """
    pass