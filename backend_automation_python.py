"""
Backend Automation Examples using Python
Comprehensive examples for API testing, database automation, and backend workflows
"""

import requests
import json
import pytest
import unittest
from datetime import datetime, timedelta
import time
import jwt
import hashlib
import hmac
from urllib.parse import urlencode
import base64

# Database libraries
import sqlite3
import pymongo
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Message Queue
import pika  # RabbitMQ

# Async support
import asyncio
import aiohttp


# =============================================================================
# PART 1: REST API TESTING WITH REQUESTS
# =============================================================================

class APITestClient:
    """Reusable API test client"""
    
    def __init__(self, base_url, api_key=None):
        self.base_url = base_url
        self.session = requests.Session()
        self.token = None
        
        if api_key:
            self.session.headers.update({"X-API-Key": api_key})
    
    def authenticate(self, username, password):
        """Authenticate and store token"""
        response = self.session.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password}
        )
        
        if response.status_code == 200:
            self.token = response.json().get("token")
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
            return True
        return False
    
    def get(self, endpoint, params=None):
        """GET request"""
        url = f"{self.base_url}{endpoint}"
        return self.session.get(url, params=params)
    
    def post(self, endpoint, data=None, json_data=None):
        """POST request"""
        url = f"{self.base_url}{endpoint}"
        return self.session.post(url, data=data, json=json_data)
    
    def put(self, endpoint, data=None, json_data=None):
        """PUT request"""
        url = f"{self.base_url}{endpoint}"
        return self.session.put(url, data=data, json=json_data)
    
    def delete(self, endpoint):
        """DELETE request"""
        url = f"{self.base_url}{endpoint}"
        return self.session.delete(url)


class RESTAPITests(unittest.TestCase):
    """REST API test examples"""
    
    @classmethod
    def setUpClass(cls):
        """Setup once for all tests"""
        cls.client = APITestClient("https://api.example.com")
        cls.client.authenticate("testuser", "testpass")
    
    def test_get_users(self):
        """Test GET endpoint"""
        response = self.client.get("/api/users")
        
        # Status code assertions
        self.assertEqual(response.status_code, 200)
        
        # Response time assertion
        self.assertLess(response.elapsed.total_seconds(), 2.0)
        
        # JSON response assertions
        data = response.json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        
        # Schema validation
        user = data[0]
        self.assertIn("id", user)
        self.assertIn("name", user)
        self.assertIn("email", user)
    
    def test_get_user_by_id(self):
        """Test GET with path parameter"""
        user_id = 1
        response = self.client.get(f"/api/users/{user_id}")
        
        self.assertEqual(response.status_code, 200)
        
        user = response.json()
        self.assertEqual(user["id"], user_id)
        self.assertIsInstance(user["name"], str)
    
    def test_create_user(self):
        """Test POST endpoint"""
        new_user = {
            "name": "Test User",
            "email": "testuser@example.com",
            "age": 30
        }
        
        response = self.client.post("/api/users", json_data=new_user)
        
        self.assertEqual(response.status_code, 201)
        
        created_user = response.json()
        self.assertIn("id", created_user)
        self.assertEqual(created_user["name"], new_user["name"])
        self.assertEqual(created_user["email"], new_user["email"])
        
        # Verify user was created
        user_id = created_user["id"]
        verify_response = self.client.get(f"/api/users/{user_id}")
        self.assertEqual(verify_response.status_code, 200)
    
    def test_update_user(self):
        """Test PUT endpoint"""
        user_id = 1
        updated_data = {
            "name": "Updated Name",
            "email": "updated@example.com"
        }
        
        response = self.client.put(f"/api/users/{user_id}", json_data=updated_data)
        
        self.assertEqual(response.status_code, 200)
        
        # Verify update
        verify_response = self.client.get(f"/api/users/{user_id}")
        user = verify_response.json()
        self.assertEqual(user["name"], updated_data["name"])
    
    def test_delete_user(self):
        """Test DELETE endpoint"""
        # Create user first
        new_user = {"name": "To Delete", "email": "delete@example.com"}
        create_response = self.client.post("/api/users", json_data=new_user)
        user_id = create_response.json()["id"]
        
        # Delete user
        response = self.client.delete(f"/api/users/{user_id}")
        self.assertEqual(response.status_code, 204)
        
        # Verify deletion
        verify_response = self.client.get(f"/api/users/{user_id}")
        self.assertEqual(verify_response.status_code, 404)
    
    def test_query_parameters(self):
        """Test with query parameters"""
        params = {
            "page": 1,
            "limit": 10,
            "sort": "name",
            "order": "asc"
        }
        
        response = self.client.get("/api/users", params=params)
        
        self.assertEqual(response.status_code, 200)
        users = response.json()
        self.assertLessEqual(len(users), 10)
    
    def test_error_handling(self):
        """Test error responses"""
        # Test 404
        response = self.client.get("/api/users/99999")
        self.assertEqual(response.status_code, 404)
        
        # Test 400 - Invalid data
        invalid_user = {"name": ""}  # Missing required fields
        response = self.client.post("/api/users", json_data=invalid_user)
        self.assertEqual(response.status_code, 400)
        
        error = response.json()
        self.assertIn("error", error)
    
    def test_authentication_required(self):
        """Test endpoints requiring authentication"""
        # Create client without auth
        unauth_client = APITestClient("https://api.example.com")
        
        response = unauth_client.get("/api/protected")
        self.assertEqual(response.status_code, 401)
    
    def test_response_headers(self):
        """Test response headers"""
        response = self.client.get("/api/users")
        
        # Check content type
        self.assertEqual(response.headers["Content-Type"], "application/json")
        
        # Check CORS headers
        self.assertIn("Access-Control-Allow-Origin", response.headers)
        
        # Check custom headers
        self.assertIn("X-Request-ID", response.headers)


# =============================================================================
# PART 2: PYTEST-BASED API TESTING
# =============================================================================

@pytest.fixture(scope="module")
def api_client():
    """Pytest fixture for API client"""
    client = APITestClient("https://api.example.com")
    client.authenticate("testuser", "testpass")
    yield client
    # Cleanup code here if needed


@pytest.fixture
def sample_user():
    """Fixture providing sample user data"""
    return {
        "name": "Test User",
        "email": f"test_{int(time.time())}@example.com",
        "age": 25
    }


class TestAPIWithPytest:
    """Pytest-based API tests"""
    
    def test_create_and_delete_user(self, api_client, sample_user):
        """Test create and delete flow"""
        # Create
        response = api_client.post("/api/users", json_data=sample_user)
        assert response.status_code == 201
        
        user_id = response.json()["id"]
        
        # Verify
        get_response = api_client.get(f"/api/users/{user_id}")
        assert get_response.status_code == 200
        
        # Delete
        delete_response = api_client.delete(f"/api/users/{user_id}")
        assert delete_response.status_code == 204
    
    @pytest.mark.parametrize("endpoint,expected_status", [
        ("/api/users", 200),
        ("/api/products", 200),
        ("/api/orders", 200),
        ("/api/invalid", 404),
    ])
    def test_endpoints(self, api_client, endpoint, expected_status):
        """Parametrized test for multiple endpoints"""
        response = api_client.get(endpoint)
        assert response.status_code == expected_status
    
    @pytest.mark.parametrize("age,should_pass", [
        (18, True),
        (25, True),
        (65, True),
        (17, False),
        (150, False),
    ])
    def test_age_validation(self, api_client, age, should_pass):
        """Test age validation"""
        user_data = {
            "name": "Test User",
            "email": f"test_{age}@example.com",
            "age": age
        }
        
        response = api_client.post("/api/users", json_data=user_data)
        
        if should_pass:
            assert response.status_code == 201
        else:
            assert response.status_code == 400


# =============================================================================
# PART 3: DATABASE AUTOMATION
# =============================================================================

class SQLiteDatabaseAutomation:
    """SQLite database automation examples"""
    
    def __init__(self, db_path="test.db"):
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        """Connect to database"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row  # Return rows as dictionaries
        return self.connection
    
    def create_tables(self):
        """Create test tables"""
        cursor = self.connection.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount DECIMAL(10, 2),
                status TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        self.connection.commit()
    
    def insert_user(self, name, email):
        """Insert user into database"""
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO users (name, email) VALUES (?, ?)",
            (name, email)
        )
        self.connection.commit()
        return cursor.lastrowid
    
    def get_user(self, user_id):
        """Get user by ID"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return dict(cursor.fetchone()) if cursor.fetchone() else None
    
    def update_user(self, user_id, name=None, email=None):
        """Update user"""
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if email:
            updates.append("email = ?")
            params.append(email)
        
        params.append(user_id)
        
        cursor = self.connection.cursor()
        cursor.execute(
            f"UPDATE users SET {', '.join(updates)} WHERE id = ?",
            params
        )
        self.connection.commit()
    
    def delete_user(self, user_id):
        """Delete user"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.connection.commit()
    
    def verify_data_integrity(self):
        """Verify database integrity"""
        cursor = self.connection.cursor()
        
        # Check for orphaned orders
        cursor.execute("""
            SELECT COUNT(*) FROM orders 
            WHERE user_id NOT IN (SELECT id FROM users)
        """)
        orphaned = cursor.fetchone()[0]
        
        return orphaned == 0
    
    def cleanup_old_records(self, days=30):
        """Delete records older than specified days"""
        cursor = self.connection.cursor()
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cursor.execute(
            "DELETE FROM orders WHERE created_at < ?",
            (cutoff_date,)
        )
        
        deleted = cursor.rowcount
        self.connection.commit()
        return deleted
    
    def close(self):
        """Close connection"""
        if self.connection:
            self.connection.close()


class SQLAlchemyAutomation:
    """SQLAlchemy ORM automation examples"""
    
    Base = declarative_base()
    
    class User(Base):
        __tablename__ = "users"
        
        id = Column(Integer, primary_key=True)
        name = Column(String(100), nullable=False)
        email = Column(String(100), unique=True, nullable=False)
        created_at = Column(DateTime, default=datetime.now)
    
    def __init__(self, connection_string="sqlite:///test.db"):
        self.engine = create_engine(connection_string)
        self.Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def create_user(self, name, email):
        """Create user using ORM"""
        user = self.User(name=name, email=email)
        self.session.add(user)
        self.session.commit()
        return user.id
    
    def get_user(self, user_id):
        """Get user by ID"""
        return self.session.query(self.User).filter_by(id=user_id).first()
    
    def get_all_users(self):
        """Get all users"""
        return self.session.query(self.User).all()
    
    def update_user(self, user_id, **kwargs):
        """Update user"""
        user = self.get_user(user_id)
        if user:
            for key, value in kwargs.items():
                setattr(user, key, value)
            self.session.commit()
    
    def delete_user(self, user_id):
        """Delete user"""
        user = self.get_user(user_id)
        if user:
            self.session.delete(user)
            self.session.commit()
    
    def close(self):
        """Close session"""
        self.session.close()


class MongoDBAutomation:
    """MongoDB automation examples"""
    
    def __init__(self, connection_string="mongodb://localhost:27017/"):
        self.client = pymongo.MongoClient(connection_string)
        self.db = self.client["test_db"]
        self.users = self.db["users"]
    
    def create_user(self, name, email, age):
        """Insert document"""
        user = {
            "name": name,
            "email": email,
            "age": age,
            "created_at": datetime.now()
        }
        result = self.users.insert_one(user)
        return str(result.inserted_id)
    
    def get_user(self, user_id):
        """Find document by ID"""
        from bson.objectid import ObjectId
        return self.users.find_one({"_id": ObjectId(user_id)})
    
    def find_users(self, query):
        """Find users matching query"""
        return list(self.users.find(query))
    
    def update_user(self, user_id, updates):
        """Update document"""
        from bson.objectid import ObjectId
        self.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": updates}
        )
    
    def delete_user(self, user_id):
        """Delete document"""
        from bson.objectid import ObjectId
        self.users.delete_one({"_id": ObjectId(user_id)})
    
    def aggregate_data(self):
        """Aggregation example"""
        pipeline = [
            {"$match": {"age": {"$gte": 18}}},
            {"$group": {
                "_id": "$age",
                "count": {"$sum": 1},
                "avg_age": {"$avg": "$age"}
            }},
            {"$sort": {"_id": 1}}
        ]
        return list(self.users.aggregate(pipeline))
    
    def close(self):
        """Close connection"""
        self.client.close()


# =============================================================================
# PART 4: MESSAGE QUEUE AUTOMATION (RabbitMQ)
# =============================================================================

class RabbitMQAutomation:
    """RabbitMQ message queue automation"""
    
    def __init__(self, host="localhost"):
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=host)
        )
        self.channel = self.connection.channel()
    
    def create_queue(self, queue_name):
        """Create queue"""
        self.channel.queue_declare(queue=queue_name, durable=True)
    
    def send_message(self, queue_name, message):
        """Send message to queue"""
        self.channel.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Make message persistent
            )
        )
    
    def consume_messages(self, queue_name, callback):
        """Consume messages from queue"""
        def wrapper(ch, method, properties, body):
            message = json.loads(body)
            callback(message)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=wrapper
        )
        
        self.channel.start_consuming()
    
    def get_queue_size(self, queue_name):
        """Get number of messages in queue"""
        method = self.channel.queue_declare(
            queue=queue_name,
            durable=True,
            passive=True
        )
        return method.method.message_count
    
    def close(self):
        """Close connection"""
        self.connection.close()


# =============================================================================
# PART 5: ASYNC API TESTING
# =============================================================================

class AsyncAPITesting:
    """Asynchronous API testing examples"""
    
    async def fetch(self, session, url):
        """Fetch single URL"""
        async with session.get(url) as response:
            return await response.json()
    
    async def fetch_multiple(self, urls):
        """Fetch multiple URLs concurrently"""
        async with aiohttp.ClientSession() as session:
            tasks = [self.fetch(session, url) for url in urls]
            return await asyncio.gather(*tasks)
    
    async def test_concurrent_requests(self):
        """Test API with concurrent requests"""
        base_url = "https://api.example.com"
        urls = [f"{base_url}/api/users/{i}" for i in range(1, 11)]
        
        start_time = time.time()
        results = await self.fetch_multiple(urls)
        elapsed = time.time() - start_time
        
        print(f"Fetched {len(results)} URLs in {elapsed:.2f} seconds")
        return results
    
    async def post_async(self, url, data):
        """Async POST request"""
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data) as response:
                return await response.json()


# =============================================================================
# PART 6: API AUTHENTICATION PATTERNS
# =============================================================================

class AuthenticationHelpers:
    """Common authentication patterns"""
    
    @staticmethod
    def basic_auth_header(username, password):
        """Generate Basic Auth header"""
        credentials = f"{username}:{password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return {"Authorization": f"Basic {encoded}"}
    
    @staticmethod
    def generate_jwt_token(payload, secret, algorithm="HS256"):
        """Generate JWT token"""
        return jwt.encode(payload, secret, algorithm=algorithm)
    
    @staticmethod
    def verify_jwt_token(token, secret, algorithm="HS256"):
        """Verify JWT token"""
        try:
            return jwt.decode(token, secret, algorithms=[algorithm])
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def generate_api_signature(secret, method, path, timestamp, body=""):
        """Generate HMAC signature for API"""
        message = f"{method}{path}{timestamp}{body}"
        signature = hmac.new(
            secret.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    @staticmethod
    def oauth2_token_request(token_url, client_id, client_secret, scope=None):
        """OAuth2 client credentials flow"""
        data = {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret
        }
        
        if scope:
            data["scope"] = scope
        
        response = requests.post(token_url, data=data)
        return response.json().get("access_token")


# =============================================================================
# PART 7: DATA VALIDATION AND SCHEMA TESTING
# =============================================================================

from jsonschema import validate, ValidationError

class SchemaValidator:
    """JSON schema validation"""
    
    USER_SCHEMA = {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string", "minLength": 1},
            "email": {"type": "string", "format": "email"},
            "age": {"type": "integer", "minimum": 0, "maximum": 150},
            "created_at": {"type": "string", "format": "date-time"}
        },
        "required": ["id", "name", "email"]
    }
    
    @staticmethod
    def validate_user(data):
        """Validate user data against schema"""
        try:
            validate(instance=data, schema=SchemaValidator.USER_SCHEMA)
            return True
        except ValidationError as e:
            print(f"Validation error: {e.message}")
            return False
    
    @staticmethod
    def validate_response_structure(response, expected_keys):
        """Validate response has expected keys"""
        data = response.json()
        missing_keys = set(expected_keys) - set(data.keys())
        
        if missing_keys:
            raise AssertionError(f"Missing keys: {missing_keys}")
        
        return True


# =============================================================================
# PART 8: BACKEND WORKFLOW AUTOMATION
# =============================================================================

class BackendWorkflowAutomation:
    """Automate common backend workflows"""
    
    def __init__(self, api_client, db_client):
        self.api = api_client
        self.db = db_client
    
    def user_registration_workflow(self, user_data):
        """Complete user registration workflow"""
        # Step 1: Validate email not exists in DB
        existing = self.db.find_users({"email": user_data["email"]})
        if existing:
            return {"success": False, "error": "Email already exists"}
        
        # Step 2: Create user via API
        response = self.api.post("/api/register", json_data=user_data)
        if response.status_code != 201:
            return {"success": False, "error": "Registration failed"}
        
        user_id = response.json()["id"]
        
        # Step 3: Verify user in database
        db_user = self.db.get_user(user_id)
        if not db_user:
            return {"success": False, "error": "User not in database"}
        
        # Step 4: Send welcome email (mock)
        self.send_welcome_email(user_data["email"])
        
        return {"success": True, "user_id": user_id}
    
    def order_processing_workflow(self, order_data):
        """Process order workflow"""
        # Validate inventory
        # Process payment
        # Create order
        # Update inventory
        # Send confirmation
        pass
    
    def send_welcome_email(self, email):
        """Mock email sending"""
        print(f"Sending welcome email to {email}")


# =============================================================================
# PART 9: ERROR HANDLING AND RETRY LOGIC
# =============================================================================

import time
from functools import wraps

def retry(max_attempts=3, delay=1, backoff=2):
    """Retry decorator with exponential backoff"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            current_delay = delay
            
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    if attempts >= max_attempts:
                        raise
                    
                    print(f"Attempt {attempts} failed: {e}. Retrying in {current_delay}s...")
                    time.sleep(current_delay)
                    current_delay *= backoff
        
        return wrapper
    return decorator


class ResilientAPIClient:
    """API client with retry and error handling"""
    
    def __init__(self, base_url):
        self.base_url = base_url
    
    @retry(max_attempts=3, delay=1)
    def get_with_retry(self, endpoint):
        """GET request with automatic retry"""
        response = requests.get(f"{self.base_url}{endpoint}")
        response.raise_for_status()
        return response.json()
    
    @retry(max_attempts=3, delay=1)
    def post_with_retry(self, endpoint, data):
        """POST request with automatic retry"""
        response = requests.post(
            f"{self.base_url}{endpoint}",
            json=data
        )
        response.raise_for_status()
        return response.json()


# =============================================================================
# PART 10: COMPREHENSIVE TEST SUITE
# =============================================================================

class BackendTestSuite(unittest.TestCase):
    """Comprehensive backend test suite"""
    
    @classmethod
    def setUpClass(cls):
        """Setup test environment"""
        cls.api = APITestClient("https://api.example.com")
        cls.api.authenticate("testuser", "testpass")
        cls.db = SQLiteDatabaseAutomation(":memory:")
        cls.db.connect()
        cls.db.create_tables()
    
    @classmethod
    def tearDownClass(cls):
        """Cleanup test environment"""
        cls.db.close()
    
    def test_end_to_end_user_flow(self):
        """Test complete user lifecycle"""
        # Create user via API
        user_data = {
            "name": "E2E Test User",
            "email": f"e2e_{int(time.time())}@example.com",
            "age": 30
        }
        
        create_response = self.api.post("/api/users", json_data=user_data)
        self.assertEqual(create_response.status_code, 201)
        
        user_id = create_response.json()["id"]
        
        # Verify in API
        get_response = self.api.get(f"/api/users/{user_id}")
        self.assertEqual(get_response.status_code, 200)
        
        # Update user
        update_data = {"name": "Updated E2E User"}
        update_response = self.api.put(
            f"/api/users/{user_id}",
            json_data=update_data
        )
        self.assertEqual(update_response.status_code, 200)
        
        # Verify update
        verify_response = self.api.get(f"/api/users/{user_id}")
        self.assertEqual(verify_response.json()["name"], update_data["name"])
        
        # Delete user
        delete_response = self.api.delete(f"/api/users/{user_id}")
        self.assertEqual(delete_response.status_code, 204)
    
    def test_database_api_consistency(self):
        """Verify database and API are in sync"""
        # Insert via database
        user_id = self.db.insert_user("DB User", "db@example.com")
        
        # Verify via API
        response = self.api.get(f"/api/users/{user_id}")
        self.assertEqual(response.status_code, 200)
        
        api_user = response.json()
        self.assertEqual(api_user["email"], "db@example.com")


if __name__ == "__main__":
    """
    Setup instructions:
    
    pip install requests pytest pymongo sqlalchemy pika aiohttp pyjwt jsonschema
    
    Run tests:
    python backend_automation.py
    
    Or with pytest:
    pytest backend_automation.py -v
    """
    unittest.main(verbosity=2)