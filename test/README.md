# Testing and Validation Suite for Autonomous Farm Digital Twin

This directory contains a comprehensive testing and validation framework for the Autonomous Farm Digital Twin project. The test suite ensures system reliability, data accuracy, and performance before deployment.

## 📁 Test Structure

```
test/
├── backend_unit_tests.py          # Unit tests for core backend functions
├── backend_integration_tests.py   # Integration tests for API endpoints
├── data_validation_tests.py       # Data validation and range checks
├── model_accuracy_tests.py        # Model accuracy validation
├── system_health_tests.py         # System health checks and monitoring
├── frontend_unit_tests.js         # Frontend React component tests
├── automated_test_pipeline.py     # Automated testing pipeline
└── README.md                      # This file
```

## 🚀 Quick Start

### Run All Tests
```bash
python test/automated_test_pipeline.py
```

### Run Specific Test Suites
```bash
# Backend tests only
python test/automated_test_pipeline.py --backend-only

# Frontend tests only
python test/automated_test_pipeline.py --frontend-only

# API tests only
python test/automated_test_pipeline.py --api-only

# System health checks only
python test/automated_test_pipeline.py --health-only

# Performance benchmarks only
python test/automated_test_pipeline.py --performance-only
```

## 📋 Test Categories

### 1. Unit Tests (`backend_unit_tests.py`)
Tests individual functions without external dependencies:
- **SpatialSoilModel**: Soil properties, moisture updates, spatial summaries
- **EconomicOptimizer**: ROI calculations, cost analysis, yield improvements
- **AutonomousDecisionEngine**: Decision logic, confidence calculations
- **DigitalTwinSynchronizer**: Sensor readings, deviation calculations
- **SpatialDatabaseManager**: Database operations, data persistence

### 2. Integration Tests (`backend_integration_tests.py`)
Tests complete API functionality with Flask test client:
- **API Endpoints**: All REST API endpoints (/api/farm/*)
- **Response Validation**: JSON structure, data types, status codes
- **Error Handling**: 404, 405, 400, 503 errors
- **CORS Headers**: Cross-origin resource sharing
- **Authentication**: API security (if implemented)

### 3. Data Validation (`data_validation_tests.py`)
Validates data ranges, types, and constraints:
- **Weather Data**: Temperature, humidity, precipitation ranges
- **Spatial Data**: Grid coordinates, soil properties, moisture levels
- **Economic Data**: Costs, ROI, confidence scores
- **Sensor Data**: Sensor readings, quality scores
- **Database Records**: Primary keys, foreign keys, timestamps

### 4. Model Accuracy (`model_accuracy_tests.py`)
Validates prediction accuracy and model performance:
- **Spatial Models**: Moisture, temperature, pH predictions
- **Economic Models**: ROI, cost, benefit predictions
- **Yield Predictions**: Crop yield forecasting accuracy
- **Autonomous Decisions**: Decision accuracy and confidence
- **Cross-Validation**: Model robustness testing

### 5. System Health (`system_health_tests.py`)
Monitors system health and performance:
- **Database Health**: Connectivity, integrity, performance
- **API Health**: Endpoint availability, response times
- **Resource Monitoring**: Memory, CPU, disk usage
- **Network Connectivity**: External API connectivity
- **Thread Health**: Background worker monitoring

### 6. Frontend Tests (`frontend_unit_tests.js`)
Tests React components and user interface:
- **Component Rendering**: Main dashboard, tabs, cards
- **User Interactions**: Navigation, button clicks, form inputs
- **API Integration**: Data fetching, error handling
- **State Management**: useState, useEffect hooks
- **Performance**: Render times, large dataset handling
- **Accessibility**: ARIA labels, keyboard navigation

## 📊 Test Results

Test results are automatically generated in the `test_results/` directory:

### Reports Generated
- **Detailed JSON Report**: Complete test results with timestamps
- **Summary Text Report**: Human-readable summary with status icons
- **Coverage Reports**: Code coverage analysis (HTML and JSON)
- **Performance Metrics**: Response times, throughput, benchmarks

### Sample Report Structure
```
test_results/
├── test_report_20241201_143022.json    # Detailed results
├── test_summary.txt                     # Human-readable summary
├── coverage/                            # Code coverage reports
│   ├── index.html
│   └── coverage.json
└── frontend_coverage/                   # Frontend coverage
    ├── lcov-report/
    └── coverage-final.json
```

## 🎯 Test Coverage Goals

| Component | Target Coverage | Current Status |
|-----------|----------------|----------------|
| Backend Core Functions | 90% | 🟡 In Progress |
| API Endpoints | 95% | 🟡 In Progress |
| Data Validation | 100% | 🟡 In Progress |
| Model Accuracy | 85% | 🟡 In Progress |
| System Health | 100% | 🟡 In Progress |
| Frontend Components | 80% | 🟡 In Progress |

## ⚙️ Configuration

### Test Environment
- **Python**: 3.8+
- **Node.js**: 16+
- **Flask**: 2.0+
- **React**: 18+
- **SQLite**: 3.x

### Dependencies
```bash
# Backend testing dependencies
pip install pytest pytest-cov requests numpy pandas scikit-learn

# Frontend testing dependencies
npm install --save-dev @testing-library/react @testing-library/jest-dom jest
```

## 🔧 Customization

### Adding New Tests
1. Create test file in appropriate category
2. Follow naming convention: `test_*.py` or `*.test.js`
3. Add to test configuration in `automated_test_pipeline.py`
4. Update this README with new test descriptions

### Test Configuration
Modify `test_config` in `automated_test_pipeline.py`:
```python
self.test_config = {
    'backend_tests': [
        'your_new_test.py',
        # ... existing tests
    ],
    'api_endpoints': [
        '/api/your/new/endpoint',
        # ... existing endpoints
    ]
}
```

### Performance Thresholds
Adjust thresholds in test files:
```python
# Example: API response time threshold
self.assertLess(result['response_time_ms'], 500)  # 500ms max
```

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Add backend to Python path
   export PYTHONPATH="${PYTHONPATH}:./backend"
   ```

2. **Database Connection Issues**
   ```bash
   # Use in-memory database for testing
   python -c "import sqlite3; sqlite3.connect(':memory:')"
   ```

3. **Frontend Dependencies**
   ```bash
   # Install missing dependencies
   cd frontend && npm install
   ```

4. **Flask Server Issues**
   ```bash
   # Check if port 5000 is available
   netstat -an | grep :5000
   ```

### Debug Mode
Run tests with verbose output:
```bash
python -m pytest test/backend_unit_tests.py -v -s
```

## 📈 Continuous Integration

### GitHub Actions (Recommended)
Create `.github/workflows/test.yml`:
```yaml
name: Test Suite
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run Test Pipeline
        run: python test/automated_test_pipeline.py
      - name: Upload Results
        uses: actions/upload-artifact@v2
        with:
          name: test-results
          path: test_results/
```

### Local CI
```bash
# Pre-commit hook
#!/bin/bash
python test/automated_test_pipeline.py
if [ $? -ne 0 ]; then
    echo "Tests failed! Please fix issues before committing."
    exit 1
fi
```

## 📚 Additional Resources

- **Pytest Documentation**: https://docs.pytest.org/
- **React Testing Library**: https://testing-library.com/docs/react-testing-library/
- **Flask Testing**: https://flask.palletsprojects.com/en/2.0.x/testing/
- **Jest Documentation**: https://jestjs.io/docs/getting-started

## 🤝 Contributing

When adding new features to the digital twin:
1. Write corresponding tests
2. Ensure all tests pass
3. Update test documentation
4. Add performance benchmarks if applicable

## 📞 Support

For test-related issues:
1. Check troubleshooting section
2. Review test logs in `test_results/`
3. Run individual test suites for isolation
4. Check system requirements and dependencies

---

**Last Updated**: December 2024  
**Version**: 1.0.0  
**Maintainer**: Digital Twin Development Team
