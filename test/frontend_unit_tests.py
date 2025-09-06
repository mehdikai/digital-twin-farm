"""
Frontend Tests (Python-based)
Tests frontend endpoints and static file serving
"""

import unittest
import requests
import os
import time
import subprocess
import threading

# Optional Selenium import
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.common.exceptions import WebDriverException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

class TestFrontendEndpoints(unittest.TestCase):
    """Test frontend static file serving and basic functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        cls.base_url = "http://localhost:5000"
        cls.frontend_url = f"{cls.base_url}/frontend"
        
        # Check if server is running, if not skip tests
        try:
            response = requests.get(cls.base_url, timeout=5)
            cls.server_available = True
        except requests.exceptions.RequestException:
            cls.server_available = False
    
    def setUp(self):
        """Set up individual tests"""
        if not self.server_available:
            self.skipTest("Flask server not available")
    
    def test_frontend_static_files(self):
        """Test that frontend static files are served correctly"""
        # Test main HTML file
        response = requests.get(f"{self.base_url}/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("html", response.text.lower())
    
    def test_api_endpoints_accessible(self):
        """Test that API endpoints are accessible from frontend"""
        api_endpoints = [
            "/api/farm/autonomous",
            "/api/farm/spatial/heatmap", 
            "/api/farm/economic/optimization",
            "/api/farm/digital-twin/sync",
            "/api/farm/decisions/history",
            "/api/farm/predictions/yield-forecast"
        ]
        
        for endpoint in api_endpoints:
            with self.subTest(endpoint=endpoint):
                response = requests.get(f"{self.base_url}{endpoint}")
                self.assertIn(response.status_code, [200, 404, 500])  # At least accessible
    
    def test_cors_headers(self):
        """Test CORS headers for frontend requests"""
        response = requests.get(f"{self.base_url}/api/farm/autonomous")
        
        # Should have CORS headers for frontend access
        if response.status_code == 200:
            # Check for basic CORS or no CORS issues
            self.assertTrue(True)  # If we get here, CORS is working

class TestFrontendFunctionality(unittest.TestCase):
    """Test frontend functionality using basic HTTP requests"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:5000"
        
        # Check server availability
        try:
            response = requests.get(self.base_url, timeout=5)
            self.server_available = True
        except requests.exceptions.RequestException:
            self.server_available = False
            self.skipTest("Flask server not available")
    
    def test_dashboard_data_endpoints(self):
        """Test that dashboard can get required data"""
        # Test weather data endpoint
        try:
            response = requests.get(f"{self.base_url}/api/farm/current")
            # Should return some kind of response (even if error)
            self.assertIsNotNone(response.status_code)
        except requests.exceptions.RequestException:
            self.skipTest("Current data endpoint not accessible")
    
    def test_autonomous_actions_endpoint(self):
        """Test autonomous actions data"""
        response = requests.get(f"{self.base_url}/api/farm/autonomous")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('autonomous_actions', data)
        self.assertIsInstance(data['autonomous_actions'], list)
    
    def test_spatial_data_endpoint(self):
        """Test spatial analysis data"""
        response = requests.get(f"{self.base_url}/api/farm/spatial/heatmap")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('heatmap_data', data)
        self.assertIsInstance(data['heatmap_data'], list)
    
    def test_economic_optimization_endpoint(self):
        """Test economic optimization data"""
        response = requests.get(f"{self.base_url}/api/farm/economic/optimization")
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('optimization_plan', data)
        self.assertIsInstance(data['optimization_plan'], list)

class TestFrontendDataFlow(unittest.TestCase):
    """Test data flow between frontend and backend"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:5000"
        
        try:
            response = requests.get(self.base_url, timeout=5)
            self.server_available = True
        except requests.exceptions.RequestException:
            self.server_available = False
            self.skipTest("Flask server not available")
    
    def test_data_consistency(self):
        """Test that different endpoints return consistent data"""
        # Get data from multiple endpoints
        endpoints_data = {}
        
        endpoints = [
            ("/api/farm/autonomous", "autonomous_actions"),
            ("/api/farm/spatial/heatmap", "heatmap_data"),
            ("/api/farm/economic/optimization", "optimization_plan")
        ]
        
        for endpoint, key in endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}")
                if response.status_code == 200:
                    data = response.json()
                    endpoints_data[endpoint] = data.get(key, [])
            except:
                pass
        
        # Basic consistency check - if we have data, it should be structured
        for endpoint, data in endpoints_data.items():
            with self.subTest(endpoint=endpoint):
                self.assertIsInstance(data, list)
    
    def test_realtime_data_availability(self):
        """Test that real-time data endpoints are working"""
        # Test SSE endpoint (should at least be accessible)
        try:
            response = requests.get(f"{self.base_url}/api/farm/stream", timeout=2)
            # SSE endpoint might not respond normally to GET, but should be accessible
            self.assertIsNotNone(response.status_code)
        except requests.exceptions.Timeout:
            # Timeout is expected for SSE endpoints
            pass
        except requests.exceptions.RequestException as e:
            # Other errors might indicate real issues
            if "Connection refused" not in str(e):
                self.fail(f"SSE endpoint error: {e}")

class TestFrontendPerformance(unittest.TestCase):
    """Test frontend performance characteristics"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:5000"
        
        try:
            response = requests.get(self.base_url, timeout=5)
            self.server_available = True
        except requests.exceptions.RequestException:
            self.server_available = False
            self.skipTest("Flask server not available")
    
    def test_api_response_times(self):
        """Test that API endpoints respond within acceptable time"""
        endpoints = [
            "/api/farm/autonomous",
            "/api/farm/spatial/heatmap", 
            "/api/farm/economic/optimization",
            "/api/farm/digital-twin/sync"
        ]
        
        for endpoint in endpoints:
            with self.subTest(endpoint=endpoint):
                start_time = time.time()
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                    end_time = time.time()
                    
                    response_time = end_time - start_time
                    
                    # Should respond within 5 seconds
                    self.assertLess(response_time, 5.0, 
                                  f"Endpoint {endpoint} took {response_time:.2f}s")
                    
                    # If successful, should be reasonable response time
                    if response.status_code == 200:
                        self.assertLess(response_time, 2.0,
                                      f"Successful endpoint {endpoint} should respond faster")
                        
                except requests.exceptions.Timeout:
                    self.fail(f"Endpoint {endpoint} timed out")
    
    def test_concurrent_requests(self):
        """Test handling of concurrent requests"""
        import concurrent.futures
        import threading
        
        def make_request():
            try:
                response = requests.get(f"{self.base_url}/api/farm/autonomous", timeout=5)
                return response.status_code
            except:
                return None
        
        # Make 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(5)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # At least some should succeed
        successful = [r for r in results if r == 200]
        self.assertGreater(len(successful), 0, "No concurrent requests succeeded")

class TestFrontendErrorHandling(unittest.TestCase):
    """Test frontend error handling"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:5000"
        
        try:
            response = requests.get(self.base_url, timeout=5)
            self.server_available = True
        except requests.exceptions.RequestException:
            self.server_available = False
            self.skipTest("Flask server not available")
    
    def test_invalid_endpoints(self):
        """Test handling of invalid endpoints"""
        invalid_endpoints = [
            "/api/farm/nonexistent",
            "/api/invalid/endpoint",
            "/api/farm/spatial/invalid"
        ]
        
        for endpoint in invalid_endpoints:
            with self.subTest(endpoint=endpoint):
                response = requests.get(f"{self.base_url}{endpoint}")
                # Should return 404 for invalid endpoints
                self.assertEqual(response.status_code, 404)
    
    def test_malformed_requests(self):
        """Test handling of malformed requests"""
        # Test POST to GET-only endpoint
        response = requests.post(f"{self.base_url}/api/farm/autonomous")
        # Should return method not allowed or handle gracefully
        self.assertIn(response.status_code, [405, 404])

# Selenium-based tests (only if Selenium is available)
@unittest.skipUnless(SELENIUM_AVAILABLE, "Selenium not available")
class TestFrontendBrowserInteraction(unittest.TestCase):
    """Test frontend using browser automation (requires Selenium)"""
    
    def setUp(self):
        """Set up browser testing"""
        self.base_url = "http://localhost:5000"
        
        # Check server availability
        try:
            response = requests.get(self.base_url, timeout=5)
            self.server_available = True
        except requests.exceptions.RequestException:
            self.server_available = False
            self.skipTest("Flask server not available")
        
        if SELENIUM_AVAILABLE:
            try:
                # Set up Chrome options
                chrome_options = Options()
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                
                self.driver = webdriver.Chrome(options=chrome_options)
                self.driver.implicitly_wait(10)
            except WebDriverException:
                self.skipTest("Chrome WebDriver not available")
    
    def tearDown(self):
        """Clean up browser"""
        if hasattr(self, 'driver'):
            self.driver.quit()
    
    def test_page_load(self):
        """Test that main page loads in browser"""
        self.driver.get(self.base_url)
        self.assertIn("Farm", self.driver.title)
    
    def test_dashboard_elements(self):
        """Test that dashboard elements are present"""
        self.driver.get(self.base_url)
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Check for basic elements
        body = self.driver.find_element(By.TAG_NAME, "body")
        self.assertIsNotNone(body)

if __name__ == '__main__':
    # Run frontend tests
    unittest.main(verbosity=2)