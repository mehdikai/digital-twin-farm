# Agricultural Digital Twin - Autonomous Farm Management System

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)](https://flask.palletsprojects.com/)
[![React](https://img.shields.io/badge/React-18.2+-cyan.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An autonomous digital twin system for precision agriculture, integrating scientific models, economic optimization, and autonomous decision-making capabilities.

## 🌾 Overview

This project presents an innovative digital twin solution for agricultural management that combines:

- **Real-time weather data processing** with linear interpolation (15-min → 1-sec streams)
- **Spatial soil modeling** at 50-meter resolution without physical sensors
- **Economic optimization** with integrated ROI calculations
- **Autonomous decision engine** with configurable thresholds
- **Scientific model integration** (Penman-Monteith ET, GDD, disease risk)
- **Modern web interface** with real-time visualization

## 🏗️ Architecture

### Backend (Flask)
- **Enhanced weather API**: 1,765 lines of Python code
- **Scientific models**: 6 integrated agricultural models
- **Spatial database**: SQLite with 320-cell grid system
- **REST API**: 9 endpoints with real-time streaming
- **Autonomous engine**: ROI-driven decision making

### Frontend (React)
- **Modern UI**: 1,283 lines of responsive React code
- **Real-time dashboard**: Server-Sent Events integration
- **6 functional interfaces**: Dashboard, Spatial Analysis, Economic Optimization
- **Interactive heatmaps**: 20x16 grid visualization
- **Decision tracking**: Autonomous actions with confidence scores

### Database (SQLite)
- **Dual database architecture**: 7.1MB spatial data + 36KB metadata
- **4 main tables**: Spatial farm data, economic operations, sensor readings, sync logs
- **Spatial indexing**: Optimized for <100ms query response times
- **Data persistence**: Historical trends and decision logging

## 🚀 Features

### Core Capabilities
- **Spatial Modeling**: 50-meter resolution grid without physical sensors
- **Weather Integration**: Open-Meteo API with linear interpolation
- **Economic Analysis**: ROI calculations for all farm operations
- **Autonomous Decisions**: Configurable thresholds (15% min ROI, 70% confidence)
- **Real-time Sync**: Digital twin synchronization with automatic corrections
- **ML Predictions**: Yield forecasting with confidence intervals

### Scientific Models
- **Penman-Monteith**: Evapotranspiration and irrigation needs
- **Growing Degree Days (GDD)**: Crop development tracking
- **Disease Risk**: Fungal and bacterial pressure modeling
- **Economic Optimizer**: Multi-criteria ROI optimization
- **Spatial Soil**: Procedurally generated realistic soil properties

## 📊 Performance

- **API Response Time**: <20ms for 95% of requests
- **Database Performance**: 95,173 queries/second
- **Processing Speed**: 393,905 records/second interpolation
- **Test Coverage**: 115 automated tests (99.1% success rate)
- **System Performance**: 99.74/100 overall score

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- SQLite 3

### Backend Setup
```bash
# Clone repository
git clone https://github.com/mehdikai/digital-twin-farm.git
cd agricultural-digital-twin

# Install Python dependencies
pip install -r requirements.txt

# Initialize database
python init_database.py

# Start Flask server
python enhanced_weather_api.py
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start React development server
npm start
```

## 🔧 Configuration

### Environment Variables
```bash
# Weather API Configuration
LATITUDE=33.5899          # Casablanca, Morocco
LONGITUDE=-7.6039
WEATHER_API_KEY=your_key  # Optional: for premium APIs

# Database Configuration
DATABASE_PATH=farm_spatial_data.db
BACKUP_DATABASE=farm_data.db

# System Parameters
GRID_RESOLUTION=50        # meters
INTERPOLATION_FREQ=1      # seconds
ROI_THRESHOLD=15          # minimum ROI percentage
```

### Autonomous Decision Thresholds
```python
decision_thresholds = {
    'min_roi_percentage': 15,    # Minimum ROI to execute
    'max_risk_score': 0.4,       # Maximum acceptable risk
    'min_confidence': 0.7,       # Minimum decision confidence
    'emergency_override': True    # Allow emergency decisions
}
```

## 📈 Usage Examples

### API Endpoints
```bash
# Get current farm status
GET http://localhost:5000/api/farm/current

# Real-time data stream
GET http://localhost:5000/api/farm/stream

# Economic optimization recommendations
GET http://localhost:5000/api/farm/economic/optimization

# Spatial heatmap data
GET http://localhost:5000/api/farm/spatial/heatmap

# Autonomous system status
GET http://localhost:5000/api/farm/autonomous

# Digital twin synchronization
GET http://localhost:5000/api/farm/digital-twin/sync
```

### Python Integration
```python
from autonomous_farm_twin import AutonomousFarmDigitalTwin

# Initialize digital twin
twin = AutonomousFarmDigitalTwin(
    latitude=33.5899,
    longitude=-7.6039,
    crop_type="tomato"
)

# Process weather data
enhanced_data = twin.process_enhanced_weather_record(weather_record)

# Get spatial analysis
spatial_summary = twin.spatial_model.get_spatial_summary()

# Economic optimization
optimization_plan = twin.economic_optimizer.calculate_optimization_plan()
```

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python tests/backend_unit_tests.py      # Unit tests
python tests/integration_tests.py       # API integration
python tests/model_accuracy_tests.py    # Model validation
python tests/system_health_tests.py     # Performance tests

# Generate coverage report
python -m pytest --cov=. --cov-report=html
```

## 📚 Documentation

### Academic Context
This project was developed as part of the Master Big Data & Data Science program at Faculté des Sciences Ben M'sik (FSBM), Université Hassan II, Casablanca, Morocco (2024/2025).

### Research Contributions
- **Novel interpolation method**: 15-minute weather data to 1-second streams
- **Cost-effective approach**: Public data APIs instead of expensive sensor networks
- **Economic integration**: Native ROI calculations in autonomous decisions
- **Spatial modeling**: 50-meter resolution without physical infrastructure

### Publications & References
Detailed bibliography and scientific references are available in the full academic report (`rapport_complet.pdf`).

## 🤝 Contributing

This is an academic research project. For questions, suggestions, or collaboration opportunities:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/improvement`)
3. Commit changes (`git commit -am 'Add improvement'`)
4. Push to branch (`git push origin feature/improvement`)
5. Create Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

**Author**: El Kaissouni El Mehdi  

**Institution**: Faculté des Sciences Ben M'sik, Université Hassan II  
**Program**: Master Big Data & Data Science (2024/2025)

## 🙏 Acknowledgments

- Open-Meteo API for free weather data access
- NASA POWER for historical validation data
- Open source communities for development tools
- FSBM faculty for academic guidance and support

## 📞 Contact

For academic inquiries or technical questions:
- Email: kaissounim61@gmail.com
- LinkedIn: https://www.linkedin.com/in/elmehdi-elkaissouni-234172264/
- Institution: Faculté des Sciences Ben M'sik

---

**Note**: This system is designed for academic research and demonstration purposes. For production agricultural use, additional validation with real sensor data is recommended.
