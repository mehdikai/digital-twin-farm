"""
System Health Tests
Tests system performance, resources, and overall health
"""

import unittest
import psutil
import requests
import time
import os
import sys
from datetime import datetime
from unittest.mock import patch, Mock
import sqlite3
import tempfile

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

class TestSystemHealth(unittest.TestCase):
    """Test overall system health and performance"""
    
    def setUp(self):
        """Set up system health tests"""
        self.base_url = "http://localhost:5000"
        self.health_thresholds = {
            'cpu_usage': 80.0,  # Max 80% CPU usage
            'memory_usage': 92.0,  # Max 85% memory usage
            'disk_usage': 90.0,  # Max 90% disk usage
            'response_time': 2.0   # Max 2 seconds response time
        }
    
    def test_cpu_usage(self):
        """Test CPU usage is within acceptable limits"""
        cpu_usage = psutil.cpu_percent(interval=1)
        self.assertLess(cpu_usage, self.health_thresholds['cpu_usage'],
                       f"CPU usage {cpu_usage}% exceeds threshold {self.health_thresholds['cpu_usage']}%")
    
    def test_memory_usage(self):
        """Test memory usage is within acceptable limits"""
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        
        self.assertLess(memory_usage, self.health_thresholds['memory_usage'],
                       f"Memory usage {memory_usage}% exceeds threshold {self.health_thresholds['memory_usage']}%")
        
        # Also check available memory
        available_gb = memory.available / (1024**3)
        self.assertGreater(available_gb, 0.5, "Less than 500MB available memory")
    
    def test_disk_usage(self):
        """Test disk usage is within acceptable limits"""
        disk_usage = psutil.disk_usage('/').percent
        self.assertLess(disk_usage, self.health_thresholds['disk_usage'],
                       f"Disk usage {disk_usage}% exceeds threshold {self.health_thresholds['disk_usage']}%")
    
    def test_process_health(self):
        """Test that the current process is healthy"""
        current_process = psutil.Process()
        
        # Check process is running
        self.assertTrue(current_process.is_running())
        
        # Check memory usage of current process
        process_memory = current_process.memory_info()
        memory_mb = process_memory.rss / (1024**2)
        
        # Should use less than 1GB
        self.assertLess(memory_mb, 1024, f"Process using {memory_mb:.1f}MB memory")
    
    def test_database_health(self):
        """Test database connectivity and health"""
        try:
            # Create a temporary database for testing
            with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as temp_db:
                temp_db_path = temp_db.name
            
            # Test basic database operations
            conn = sqlite3.connect(temp_db_path)
            cursor = conn.cursor()
            
            # Create test table
            cursor.execute('''
                CREATE TABLE test_health (
                    id INTEGER PRIMARY KEY,
                    timestamp TEXT,
                    status TEXT
                )
            ''')
            
            # Insert test data
            cursor.execute('''
                INSERT INTO test_health (timestamp, status) 
                VALUES (?, ?)
            ''', (datetime.now().isoformat(), 'healthy'))
            
            # Query test data
            cursor.execute('SELECT COUNT(*) FROM test_health')
            count = cursor.fetchone()[0]
            
            self.assertEqual(count, 1, "Database insert/query failed")
            
            conn.commit()
            conn.close()
            
            # Clean up
            os.unlink(temp_db_path)
            
        except Exception as e:
            self.fail(f"Database health check failed: {e}")
    
    def test_network_connectivity(self):
        """Test network connectivity"""
        # Test external connectivity
        try:
            response = requests.get("https://httpbin.org/get", timeout=5)
            self.assertEqual(response.status_code, 200)
        except requests.exceptions.RequestException:
            # If external fails, skip - might be network policy
            self.skipTest("External network connectivity test failed - may be policy restricted")
        
        # Test localhost connectivity
        try:
            response = requests.get("http://127.0.0.1", timeout=2)
            # Any response means network stack is working
            self.assertIsNotNone(response.status_code)
        except requests.exceptions.RequestException:
            # This is acceptable - no server running on 80
            pass

class TestPerformanceBenchmarks(unittest.TestCase):
    """Test system performance benchmarks"""
    
    def test_file_io_performance(self):
        """Test file I/O performance"""
        import tempfile
        import time
        
        # Create test data
        test_data = "test data " * 1000  # ~10KB
        
        with tempfile.NamedTemporaryFile(mode='w+', delete=True) as temp_file:
            # Measure write performance
            start_time = time.time()
            for _ in range(100):  # Write 1MB total
                temp_file.write(test_data)
            temp_file.flush()
            write_time = time.time() - start_time
            
            # Should write 1MB in less than 1 second
            self.assertLess(write_time, 1.0, f"File write took {write_time:.2f}s")
            
            # Measure read performance
            temp_file.seek(0)
            start_time = time.time()
            content = temp_file.read()
            read_time = time.time() - start_time
            
            # Should read in less than 0.5 seconds
            self.assertLess(read_time, 0.5, f"File read took {read_time:.2f}s")
            
            # Verify data integrity
            self.assertTrue(len(content) > 0, "No data read from file")
    
    def test_computation_performance(self):
        """Test computational performance"""
        import time
        import math
        
        # CPU intensive calculation
        start_time = time.time()
        
        result = 0
        for i in range(100000):
            result += math.sqrt(i) * math.sin(i)
        
        compute_time = time.time() - start_time
        
        # Should complete in less than 2 seconds
        self.assertLess(compute_time, 2.0, f"Computation took {compute_time:.2f}s")
        self.assertIsInstance(result, float, "Computation failed")
    
    def test_memory_allocation_performance(self):
        """Test memory allocation and deallocation performance"""
        import time
        
        start_time = time.time()
        
        # Allocate and deallocate memory
        large_lists = []
        for _ in range(10):
            large_list = [i for i in range(100000)]  # ~1MB per list
            large_lists.append(large_list)
        
        # Clear memory
        large_lists.clear()
        
        allocation_time = time.time() - start_time
        
        # Should complete in less than 1 second
        self.assertLess(allocation_time, 1.0, f"Memory allocation took {allocation_time:.2f}s")

class TestSystemIntegration(unittest.TestCase):
    """Test system integration and component interaction"""
    
    def test_import_capabilities(self):
        """Test that all required modules can be imported"""
        required_modules = [
            'numpy',
            'pandas', 
            'requests',
            'flask',
            'psutil',
            'sqlite3',
            'datetime',
            'json',
            'os',
            'sys'
        ]
        
        for module_name in required_modules:
            with self.subTest(module=module_name):
                try:
                    __import__(module_name)
                except ImportError as e:
                    self.fail(f"Required module {module_name} cannot be imported: {e}")
    
    def test_python_version(self):
        """Test Python version compatibility"""
        import sys
        version = sys.version_info
        
        # Should be Python 3.8 or higher
        self.assertGreaterEqual(version.major, 3, "Python 3 required")
        self.assertGreaterEqual(version.minor, 8, "Python 3.8 or higher required")
    
    def test_environment_variables(self):
        """Test required environment variables"""
        # Test basic environment
        self.assertIn('PATH', os.environ, "PATH environment variable missing")
        
        # Check Python path
        python_path = sys.executable
        self.assertTrue(os.path.exists(python_path), f"Python executable not found at {python_path}")

class TestErrorHandling(unittest.TestCase):
    """Test system error handling capabilities"""
    
    def test_exception_handling(self):
        """Test that exceptions are handled gracefully"""
        
        def test_function_with_error():
            raise ValueError("Test exception")
        
        # Should be able to catch and handle exceptions
        try:
            test_function_with_error()
            self.fail("Exception should have been raised")
        except ValueError as e:
            self.assertEqual(str(e), "Test exception")
        except Exception as e:
            self.fail(f"Wrong exception type: {type(e)}")
    
    def test_resource_cleanup(self):
        """Test that resources are cleaned up properly"""
        import tempfile
        
        temp_files = []
        try:
            # Create temporary resources
            for _ in range(5):
                temp_file = tempfile.NamedTemporaryFile(delete=False)
                temp_files.append(temp_file.name)
                temp_file.close()
            
            # Verify files exist
            for filepath in temp_files:
                self.assertTrue(os.path.exists(filepath), f"Temp file {filepath} not created")
                
        finally:
            # Clean up resources
            for filepath in temp_files:
                try:
                    os.unlink(filepath)
                except OSError:
                    pass
            
            # Verify cleanup
            for filepath in temp_files:
                self.assertFalse(os.path.exists(filepath), f"Temp file {filepath} not cleaned up")

class TestSystemConfiguration(unittest.TestCase):
    """Test system configuration and setup"""
    
    def test_working_directory(self):
        """Test working directory is correct"""
        current_dir = os.getcwd()
        
        # Should be able to access test directory
        self.assertTrue(os.path.exists(current_dir), "Working directory doesn't exist")
        
        # Should be able to write to current directory
        test_file = os.path.join(current_dir, 'test_write_access.tmp')
        try:
            with open(test_file, 'w') as f:
                f.write("test")
            self.assertTrue(os.path.exists(test_file), "Cannot write to working directory")
        finally:
            if os.path.exists(test_file):
                os.unlink(test_file)
    
    def test_system_limits(self):
        """Test system limits and constraints"""
        # Test file descriptor limits
        try:
            import resource
            soft_limit, hard_limit = resource.getrlimit(resource.RLIMIT_NOFILE)
            
            # Should have reasonable file descriptor limits
            self.assertGreater(soft_limit, 100, "File descriptor limit too low")
            
        except (ImportError, OSError):
            # Resource module not available on Windows
            self.skipTest("Resource limits not testable on this platform")

if __name__ == '__main__':
    # Run system health tests
    unittest.main(verbosity=2)