"""
Automated Testing Pipeline
CI/CD pipeline for running all tests automatically
"""

import os
import sys
import subprocess
import json
import time
import requests
from datetime import datetime
from pathlib import Path

class AutomatedTestPipeline:
    """Automated testing pipeline for the digital twin project"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        self.test_dir = self.project_root / "test"
        self.results_dir = self.project_root / "test_results"
        
        # Create results directory
        self.results_dir.mkdir(exist_ok=True)
        
        # Test configuration
        self.test_config = {
            'backend_tests': [
                'backend_unit_tests.py',
                'backend_integration_tests.py',
                'data_validation_tests.py',
                'model_accuracy_tests.py',
                'system_health_tests.py'
            ],
            'frontend_tests': [
                'frontend_unit_tests.js'
            ],
            'api_endpoints': [
                '/api/farm/current',
                '/api/farm/autonomous',
                '/api/farm/spatial/heatmap',
                '/api/farm/economic/optimization',
                '/api/farm/digital-twin/sync',
                '/api/farm/decisions/history',
                '/api/farm/predictions/yield-forecast'
            ]
        }
        
        self.test_results = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'unknown',
            'backend_tests': {},
            'frontend_tests': {},
            'api_tests': {},
            'system_health': {},
            'performance_benchmarks': {},
            'summary': {
                'total_tests': 0,
                'passed_tests': 0,
                'failed_tests': 0,
                'skipped_tests': 0,
                'coverage_percentage': 0
            }
        }
    
    def run_backend_tests(self):
        """Run all backend Python tests"""
        print("🔧 Running Backend Tests...")
        
        if not self.backend_dir.exists():
            print("❌ Backend directory not found")
            return False
        
        # Change to backend directory
        os.chdir(self.backend_dir)
        
        for test_file in self.test_config['backend_tests']:
            test_path = self.test_dir / test_file
            if not test_path.exists():
                print(f"⚠️  Test file {test_file} not found, skipping...")
                continue
            
            print(f"  Running {test_file}...")
            try:
                # Run test with coverage
                result = subprocess.run([
                    sys.executable, '-m', 'pytest', 
                    str(test_path), 
                    '--verbose', 
                    '--tb=short',
                    '--cov=enhanced_weather_api',
                    '--cov-report=html:../test_results/coverage',
                    '--cov-report=json:../test_results/coverage.json'
                ], capture_output=True, text=True, timeout=300)
                
                # Parse results
                test_name = test_file.replace('.py', '')
                self.test_results['backend_tests'][test_name] = {
                    'status': 'passed' if result.returncode == 0 else 'failed',
                    'output': result.stdout,
                    'errors': result.stderr,
                    'return_code': result.returncode
                }
                
                if result.returncode == 0:
                    print(f"  ✅ {test_file} - PASSED")
                else:
                    print(f"  ❌ {test_file} - FAILED")
                    print(f"     Error: {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                print(f"  ⏰ {test_file} - TIMEOUT")
                self.test_results['backend_tests'][test_name] = {
                    'status': 'timeout',
                    'output': '',
                    'errors': 'Test timed out after 5 minutes',
                    'return_code': -1
                }
            except Exception as e:
                print(f"  💥 {test_file} - ERROR: {e}")
                self.test_results['backend_tests'][test_name] = {
                    'status': 'error',
                    'output': '',
                    'errors': str(e),
                    'return_code': -1
                }
        
        return True
    
    def run_frontend_tests(self):
        """Run frontend React tests"""
        print("🎨 Running Frontend Tests...")
        
        if not self.frontend_dir.exists():
            print("❌ Frontend directory not found")
            return False
        
        # Change to frontend directory
        os.chdir(self.frontend_dir)
        
        # Check if node_modules exists
        if not (self.frontend_dir / "node_modules").exists():
            print("📦 Installing frontend dependencies...")
            try:
                subprocess.run(['npm', 'install'], check=True, capture_output=True)
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install dependencies: {e}")
                return False
        
        # Run tests
        for test_file in self.test_config['frontend_tests']:
            test_path = self.test_dir / test_file
            if not test_path.exists():
                print(f"⚠️  Test file {test_file} not found, skipping...")
                continue
            
            print(f"  Running {test_file}...")
            try:
                # Run Jest tests
                result = subprocess.run([
                    'npm', 'test', 
                    '--', 
                    '--testPathPattern=' + str(test_path),
                    '--verbose',
                    '--coverage',
                    '--coverageDirectory=../test_results/frontend_coverage'
                ], capture_output=True, text=True, timeout=300)
                
                test_name = test_file.replace('.js', '')
                self.test_results['frontend_tests'][test_name] = {
                    'status': 'passed' if result.returncode == 0 else 'failed',
                    'output': result.stdout,
                    'errors': result.stderr,
                    'return_code': result.returncode
                }
                
                if result.returncode == 0:
                    print(f"  ✅ {test_file} - PASSED")
                else:
                    print(f"  ❌ {test_file} - FAILED")
                    print(f"     Error: {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                print(f"  ⏰ {test_file} - TIMEOUT")
                self.test_results['frontend_tests'][test_name] = {
                    'status': 'timeout',
                    'output': '',
                    'errors': 'Test timed out after 5 minutes',
                    'return_code': -1
                }
            except Exception as e:
                print(f"  💥 {test_file} - ERROR: {e}")
                test_name = test_file.replace('.js', '')
                self.test_results['frontend_tests'][test_name] = {
                    'status': 'error',
                    'output': '',
                    'errors': str(e),
                    'return_code': -1
                }
        
        return True
    
    def run_api_tests(self):
        """Run API endpoint tests"""
        print("🌐 Running API Tests...")
        
        # Start the Flask server in background
        print("  Starting Flask server...")
        try:
            server_process = subprocess.Popen([
                sys.executable, 'enhanced_weather_api.py'
            ], cwd=self.backend_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for server to start
            time.sleep(5)
            
            base_url = "http://localhost:5000"
            
            for endpoint in self.test_config['api_endpoints']:
                print(f"  Testing {endpoint}...")
                try:
                    response = requests.get(f"{base_url}{endpoint}", timeout=10)
                    
                    self.test_results['api_tests'][endpoint] = {
                        'status': 'passed' if response.status_code == 200 else 'failed',
                        'status_code': response.status_code,
                        'response_time_ms': response.elapsed.total_seconds() * 1000,
                        'content_length': len(response.content)
                    }
                    
                    if response.status_code == 200:
                        print(f"    ✅ {endpoint} - PASSED ({response.status_code})")
                    else:
                        print(f"    ❌ {endpoint} - FAILED ({response.status_code})")
                        
                except requests.exceptions.RequestException as e:
                    print(f"    💥 {endpoint} - ERROR: {e}")
                    self.test_results['api_tests'][endpoint] = {
                        'status': 'error',
                        'error': str(e)
                    }
            
            # Stop server
            server_process.terminate()
            server_process.wait()
            
        except Exception as e:
            print(f"❌ Failed to start server: {e}")
            return False
        
        return True
    
    def run_system_health_checks(self):
        """Run system health checks"""
        print("🏥 Running System Health Checks...")
        
        try:
            # Import and run health checks
            sys.path.append(str(self.backend_dir))
            from system_health import (
                check_database_health, check_api_health, check_memory_usage,
                check_cpu_usage, check_disk_space, check_network_connectivity
            )
            
            # Database health
            print("  Checking database health...")
            db_health = check_database_health(":memory:")
            self.test_results['system_health']['database'] = db_health
            
            # Memory usage
            print("  Checking memory usage...")
            memory_health = check_memory_usage()
            self.test_results['system_health']['memory'] = memory_health
            
            # CPU usage
            print("  Checking CPU usage...")
            cpu_health = check_cpu_usage()
            self.test_results['system_health']['cpu'] = cpu_health
            
            # Disk space
            print("  Checking disk space...")
            disk_health = check_disk_space()
            self.test_results['system_health']['disk'] = disk_health
            
            # Network connectivity
            print("  Checking network connectivity...")
            network_health = check_network_connectivity()
            self.test_results['system_health']['network'] = network_health
            
            # Overall health assessment
            overall_healthy = all([
                db_health.get('connected', False),
                memory_health.get('memory_healthy', False),
                cpu_health.get('cpu_healthy', False),
                disk_health.get('disk_healthy', False),
                network_health.get('external_apis_healthy', False)
            ])
            
            self.test_results['system_health']['overall_healthy'] = overall_healthy
            
            if overall_healthy:
                print("  ✅ System Health - PASSED")
            else:
                print("  ❌ System Health - FAILED")
                
        except Exception as e:
            print(f"  💥 System Health Checks - ERROR: {e}")
            self.test_results['system_health']['error'] = str(e)
        
        return True
    
    def run_performance_benchmarks(self):
        """Run performance benchmarks"""
        print("⚡ Running Performance Benchmarks...")
        
        try:
            # Import and run benchmarks
            sys.path.append(str(self.backend_dir))
            from system_health import run_performance_benchmarks
            
            print("  Running performance benchmarks...")
            benchmarks = run_performance_benchmarks()
            self.test_results['performance_benchmarks'] = benchmarks
            
            # Check performance thresholds
            overall_score = benchmarks.get('overall_score', 0)
            if overall_score >= 80:
                print(f"  ✅ Performance - EXCELLENT ({overall_score}/100)")
            elif overall_score >= 60:
                print(f"  ⚠️  Performance - GOOD ({overall_score}/100)")
            else:
                print(f"  ❌ Performance - POOR ({overall_score}/100)")
                
        except Exception as e:
            print(f"  💥 Performance Benchmarks - ERROR: {e}")
            self.test_results['performance_benchmarks']['error'] = str(e)
        
        return True
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("📊 Generating Test Report...")
        
        # Calculate summary statistics
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        skipped_tests = 0
        
        # Backend tests
        for test_name, result in self.test_results['backend_tests'].items():
            total_tests += 1
            if result['status'] == 'passed':
                passed_tests += 1
            elif result['status'] == 'failed':
                failed_tests += 1
            else:
                skipped_tests += 1
        
        # Frontend tests
        for test_name, result in self.test_results['frontend_tests'].items():
            total_tests += 1
            if result['status'] == 'passed':
                passed_tests += 1
            elif result['status'] == 'failed':
                failed_tests += 1
            else:
                skipped_tests += 1
        
        # API tests
        for endpoint, result in self.test_results['api_tests'].items():
            total_tests += 1
            if result['status'] == 'passed':
                passed_tests += 1
            else:
                failed_tests += 1
        
        # Update summary
        self.test_results['summary'] = {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'skipped_tests': skipped_tests,
            'coverage_percentage': (passed_tests / total_tests * 100) if total_tests > 0 else 0
        }
        
        # Determine overall status
        if failed_tests == 0 and skipped_tests == 0:
            self.test_results['overall_status'] = 'passed'
        elif failed_tests == 0:
            self.test_results['overall_status'] = 'passed_with_skips'
        else:
            self.test_results['overall_status'] = 'failed'
        
        # Save detailed report
        report_file = self.results_dir / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        
        # Generate summary report
        summary_file = self.results_dir / "test_summary.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("AUTONOMOUS FARM DIGITAL TWIN - TEST SUMMARY\n")
            f.write("=" * 60 + "\n")
            f.write(f"Timestamp: {self.test_results['timestamp']}\n")
            f.write(f"Overall Status: {self.test_results['overall_status'].upper()}\n")
            f.write(f"Total Tests: {total_tests}\n")
            f.write(f"Passed: {passed_tests}\n")
            f.write(f"Failed: {failed_tests}\n")
            f.write(f"Skipped: {skipped_tests}\n")
            f.write(f"Success Rate: {self.test_results['summary']['coverage_percentage']:.1f}%\n")
            f.write("\n")
            
            # Backend tests summary
            f.write("BACKEND TESTS:\n")
            f.write("-" * 20 + "\n")
            for test_name, result in self.test_results['backend_tests'].items():
                status_icon = "[PASS]" if result['status'] == 'passed' else "[FAIL]"
                f.write(f"{status_icon} {test_name}: {result['status']}\n")
            f.write("\n")
            
            # Frontend tests summary
            f.write("FRONTEND TESTS:\n")
            f.write("-" * 20 + "\n")
            for test_name, result in self.test_results['frontend_tests'].items():
                status_icon = "[PASS]" if result['status'] == 'passed' else "[FAIL]"
                f.write(f"{status_icon} {test_name}: {result['status']}\n")
            f.write("\n")
            
            # API tests summary
            f.write("API TESTS:\n")
            f.write("-" * 20 + "\n")
            for endpoint, result in self.test_results['api_tests'].items():
                status_icon = "[PASS]" if result['status'] == 'passed' else "[FAIL]"
                f.write(f"{status_icon} {endpoint}: {result['status']}\n")
            f.write("\n")
            
            # System health summary
            f.write("SYSTEM HEALTH:\n")
            f.write("-" * 20 + "\n")
            system_health = self.test_results['system_health']
            if 'overall_healthy' in system_health:
                status_icon = "[PASS]" if system_health['overall_healthy'] else "[FAIL]"
                f.write(f"{status_icon} Overall Health: {'HEALTHY' if system_health['overall_healthy'] else 'UNHEALTHY'}\n")
            f.write("\n")
            
            # Performance summary
            f.write("PERFORMANCE:\n")
            f.write("-" * 20 + "\n")
            perf_benchmarks = self.test_results['performance_benchmarks']
            if 'overall_score' in perf_benchmarks:
                score = perf_benchmarks['overall_score']
                f.write(f"Overall Score: {score}/100\n")
                if score >= 80:
                    f.write("Performance Rating: EXCELLENT\n")
                elif score >= 60:
                    f.write("Performance Rating: GOOD\n")
                else:
                    f.write("Performance Rating: NEEDS IMPROVEMENT\n")
        
        print(f"📄 Detailed report saved to: {report_file}")
        print(f"📋 Summary report saved to: {summary_file}")
        
        return report_file, summary_file
    
    def run_full_pipeline(self):
        """Run the complete testing pipeline"""
        print("🚀 Starting Automated Testing Pipeline")
        print("=" * 50)
        
        start_time = time.time()
        
        # Run all test suites
        success = True
        
        # Backend tests
        if not self.run_backend_tests():
            success = False
        
        # Frontend tests
        if not self.run_frontend_tests():
            success = False
        
        # API tests
        if not self.run_api_tests():
            success = False
        
        # System health checks
        if not self.run_system_health_checks():
            success = False
        
        # Performance benchmarks
        if not self.run_performance_benchmarks():
            success = False
        
        # Generate report
        report_file, summary_file = self.generate_test_report()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print("\n" + "=" * 50)
        print("🏁 Testing Pipeline Complete")
        print(f"⏱️  Total Duration: {duration:.2f} seconds")
        print(f"📊 Overall Status: {self.test_results['overall_status'].upper()}")
        print(f"📈 Success Rate: {self.test_results['summary']['coverage_percentage']:.1f}%")
        print("=" * 50)
        
        # Print summary
        with open(summary_file, 'r') as f:
            print(f.read())
        
        return success

def main():
    """Main entry point for the testing pipeline"""
    pipeline = AutomatedTestPipeline()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == '--backend-only':
            print("🔧 Running Backend Tests Only...")
            pipeline.run_backend_tests()
            pipeline.generate_test_report()
        elif sys.argv[1] == '--frontend-only':
            print("🎨 Running Frontend Tests Only...")
            pipeline.run_frontend_tests()
            pipeline.generate_test_report()
        elif sys.argv[1] == '--api-only':
            print("🌐 Running API Tests Only...")
            pipeline.run_api_tests()
            pipeline.generate_test_report()
        elif sys.argv[1] == '--health-only':
            print("🏥 Running Health Checks Only...")
            pipeline.run_system_health_checks()
            pipeline.generate_test_report()
        elif sys.argv[1] == '--performance-only':
            print("⚡ Running Performance Benchmarks Only...")
            pipeline.run_performance_benchmarks()
            pipeline.generate_test_report()
        else:
            print("Usage: python automated_test_pipeline.py [--backend-only|--frontend-only|--api-only|--health-only|--performance-only]")
            print("Running full pipeline...")
            pipeline.run_full_pipeline()
    else:
        # Run full pipeline
        pipeline.run_full_pipeline()

if __name__ == "__main__":
    main()
