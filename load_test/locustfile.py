#!/usr/bin/env python3
"""
Locust load test configuration for Findly AI Search API.
Simulates realistic user behavior with search queries, autocomplete, and AI learning features.
"""

import random
import time
from locust import HttpUser, task, between
from typing import Dict, Any


class FindlyUser(HttpUser):
    """Simulates a user interacting with the Findly AI Search API."""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    
    def on_start(self):
        """Initialize user session."""
        self.search_queries = [
            "rode schoenen",
            "blauwe jeans",
            "zwarte tas",
            "witte shirt",
            "groene jurk",
            "bruine laarzen",
            "grijze hoodie",
            "roze blouse",
            "gele zonnebril",
            "paarse sjaal"
        ]
        
        self.autocomplete_queries = [
            "schoe", "jean", "tas", "shirt", "jurk", "laar", "hood", "blou", "zonn", "sjaa"
        ]
        
        self.price_queries = [
            "schoenen onder 50 euro",
            "jeans tussen 30 en 80 euro",
            "tas boven 100 euro",
            "shirt rond 25 euro",
            "jurk onder 75 euro"
        ]
    
    @task(3)
    def search_products(self):
        """Search for products (most common action)."""
        query = random.choice(self.search_queries)
        
        payload = {
            "query": query,
            "page": random.randint(1, 3),
            "limit": random.choice([10, 25, 50]),
            "similarity_threshold": random.uniform(0.6, 0.9)
        }
        
        # Add price filters occasionally
        if random.random() < 0.3:
            payload["min_price"] = random.randint(10, 50)
            payload["max_price"] = random.randint(100, 500)
        
        with self.client.post(
            "/api/products/search",
            json=payload,
            headers={"Content-Type": "application/json"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "results" in data and "pagination" in data:
                    response.success()
                else:
                    response.failure("Invalid response format")
            elif response.status_code == 429:
                response.success()  # Rate limiting is expected
            else:
                response.failure(f"Unexpected status code: {response.status_code}")
    
    @task(2)
    def autocomplete(self):
        """Get autocomplete suggestions."""
        query = random.choice(self.autocomplete_queries)
        
        with self.client.get(
            "/api/products/autocomplete",
            params={
                "query": query,
                "limit": random.randint(5, 15)
            },
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "suggestions" in data:
                    response.success()
                else:
                    response.failure("Invalid autocomplete response")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Autocomplete failed: {response.status_code}")
    

    
    @task(1)
    def search_with_price_intent(self):
        """Search with price intent detection."""
        query = random.choice(self.price_queries)
        
        payload = {
            "query": query,
            "page": 1,
            "limit": 25
        }
        
        with self.client.post(
            "/api/products/search",
            json=payload,
            headers={"Content-Type": "application/json"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "results" in data:
                    response.success()
                else:
                    response.failure("Invalid price search response")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Price search failed: {response.status_code}")
    
    @task(1)
    def transfer_learning(self):
        """Test transfer learning functionality."""
        store_ids = ["store_123", "store_456", "store_789", "test_store"]
        store_id = random.choice(store_ids)
        
        payload = {
            "target_store_id": store_id,
            "limit": random.randint(3, 8)
        }
        
        with self.client.post(
            "/api/ai-learning/transfer-learning/similar-stores",
            json=payload,
            headers={"Content-Type": "application/json"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if "similar_stores" in data:
                    response.success()
                else:
                    response.failure("Invalid transfer learning response")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Transfer learning failed: {response.status_code}")
    
    @task(1)
    def health_checks(self):
        """Check various health endpoints."""
        health_endpoints = [
            "/health",
            "/api/ai-learning/health",
            "/api/benchmark/health"
        ]
        
        endpoint = random.choice(health_endpoints)
        
        with self.client.get(endpoint, catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if "status" in data:
                    response.success()
                else:
                    response.failure("Invalid health check response")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Health check failed: {response.status_code}")
    
    @task(1)
    def submit_feedback(self):
        """Submit search feedback."""
        query = random.choice(self.search_queries)
        
        payload = {
            "query": query,
            "result_count": random.randint(5, 50),
            "user_satisfaction": random.randint(1, 5),
            "feedback_text": f"Test feedback for {query}"
        }
        
        with self.client.post(
            "/api/feedback/search",
            json=payload,
            headers={"Content-Type": "application/json"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    response.success()
                else:
                    response.failure("Feedback submission failed")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Feedback submission failed: {response.status_code}")
    
    @task(1)
    def get_metrics(self):
        """Get benchmark metrics."""
        with self.client.get("/api/benchmark/metrics", catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict):
                    response.success()
                else:
                    response.failure("Invalid metrics response")
            elif response.status_code == 429:
                response.success()
            else:
                response.failure(f"Metrics failed: {response.status_code}")


class FindlyLoadTest(HttpUser):
    """Heavy load test user for stress testing."""
    
    wait_time = between(0.1, 0.5)  # Very fast requests
    
    @task(10)
    def rapid_search(self):
        """Make rapid search requests."""
        query = f"test_query_{random.randint(1, 1000)}"
        
        payload = {
            "query": query,
            "page": 1,
            "limit": 10
        }
        
        self.client.post(
            "/api/products/search",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
    
    @task(5)
    def rapid_autocomplete(self):
        """Make rapid autocomplete requests."""
        query = f"test_{random.randint(1, 100)}"
        
        self.client.get(
            "/api/products/autocomplete",
            params={"query": query, "limit": 5}
        )
    
    @task(1)
    def health_check(self):
        """Check health endpoint."""
        self.client.get("/health")


# Load test configuration
def get_load_test_config() -> Dict[str, Any]:
    """Get load test configuration."""
    return {
        "host": "http://localhost:8000",
        "users": 100,
        "spawn_rate": 10,
        "run_time": "10m",
        "stop_timeout": 30,
        "headless": True,
        "html": "load_test/reports/locust_report.html",
        "csv": "load_test/reports/locust_stats"
    } 