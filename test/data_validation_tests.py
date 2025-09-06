"""
Data Validation Tests
Validates data ranges, types, and constraints
"""

import unittest
import sys
import os
import json
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Import validation functions (to be created)
from data_validator import (
    validate_weather_data, validate_spatial_data, validate_economic_data,
    validate_sensor_data, validate_autonomous_action, validate_database_record
)

class TestWeatherDataValidation(unittest.TestCase):
    """Test weather data validation"""
    
    def test_valid_weather_data(self):
        """Test valid weather data passes validation"""
        valid_data = {
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0,
            'wind_speed_10m': 2.0,
            'shortwave_radiation': 800.0,
            'dew_point_2m': 17.0,
            'wind_direction_10m': 180.0,
            'wind_gusts_10m': 5.0,
            'weather_code': 1,
            'time': datetime.now().isoformat()
        }
        
        result = validate_weather_data(valid_data)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_temperature_range_validation(self):
        """Test temperature range validation"""
        # Test extreme temperatures
        extreme_cold = {'temperature_2m': -100.0}
        extreme_hot = {'temperature_2m': 100.0}
        
        cold_result = validate_weather_data(extreme_cold)
        hot_result = validate_weather_data(extreme_hot)
        
        self.assertFalse(cold_result['valid'])
        self.assertFalse(hot_result['valid'])
        self.assertIn('temperature_2m', cold_result['errors'])
        self.assertIn('temperature_2m', hot_result['errors'])
    
    def test_humidity_range_validation(self):
        """Test humidity range validation"""
        # Test invalid humidity values
        invalid_humidity = {'relative_humidity_2m': 150.0}  # > 100%
        negative_humidity = {'relative_humidity_2m': -10.0}  # < 0%
        
        high_result = validate_weather_data(invalid_humidity)
        low_result = validate_weather_data(negative_humidity)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('relative_humidity_2m', high_result['errors'])
        self.assertIn('relative_humidity_2m', low_result['errors'])
    
    def test_precipitation_validation(self):
        """Test precipitation validation"""
        # Test negative precipitation
        negative_precip = {'precipitation': -5.0}
        
        result = validate_weather_data(negative_precip)
        self.assertFalse(result['valid'])
        self.assertIn('precipitation', result['errors'])
    
    def test_wind_speed_validation(self):
        """Test wind speed validation"""
        # Test negative wind speed
        negative_wind = {'wind_speed_10m': -2.0}
        
        result = validate_weather_data(negative_wind)
        self.assertFalse(result['valid'])
        self.assertIn('wind_speed_10m', result['errors'])
    
    def test_solar_radiation_validation(self):
        """Test solar radiation validation"""
        # Test negative radiation
        negative_radiation = {'shortwave_radiation': -100.0}
        
        result = validate_weather_data(negative_radiation)
        self.assertFalse(result['valid'])
        self.assertIn('shortwave_radiation', result['errors'])
    
    def test_missing_required_fields(self):
        """Test missing required fields"""
        incomplete_data = {
            'temperature_2m': 25.0
            # Missing other required fields
        }
        
        result = validate_weather_data(incomplete_data)
        self.assertFalse(result['valid'])
        self.assertIn('missing_fields', result['errors'])
    
    def test_data_type_validation(self):
        """Test data type validation"""
        wrong_type_data = {
            'temperature_2m': 'not_a_number',
            'relative_humidity_2m': '60%',
            'precipitation': None
        }
        
        result = validate_weather_data(wrong_type_data)
        self.assertFalse(result['valid'])
        self.assertIn('type_errors', result['errors'])

class TestSpatialDataValidation(unittest.TestCase):
    """Test spatial data validation"""
    
    def test_valid_spatial_data(self):
        """Test valid spatial data passes validation"""
        valid_data = {
            'grid_x': 5,
            'grid_y': 3,
            'latitude': 33.5899,
            'longitude': -7.6039,
            'soil_moisture_percent': 65.0,
            'soil_temperature': 22.0,
            'soil_ph': 6.8,
            'soil_ec': 1.2,
            'water_stress': 0.3,
            'gdd_accumulated': 500.0,
            'crop_stage': 'vegetative',
            'disease_risk_fungal': 30.0,
            'disease_risk_bacterial': 25.0,
            'yield_prediction': 3500.0,
            'ndvi': 0.7
        }
        
        result = validate_spatial_data(valid_data)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_grid_coordinates_validation(self):
        """Test grid coordinates validation"""
        # Test negative coordinates
        negative_coords = {'grid_x': -1, 'grid_y': -5}
        
        result = validate_spatial_data(negative_coords)
        self.assertFalse(result['valid'])
        self.assertIn('grid_coordinates', result['errors'])
    
    def test_latitude_longitude_validation(self):
        """Test latitude/longitude validation"""
        # Test out of range coordinates
        invalid_lat = {'latitude': 100.0}  # > 90
        invalid_lon = {'longitude': 200.0}  # > 180
        
        lat_result = validate_spatial_data(invalid_lat)
        lon_result = validate_spatial_data(invalid_lon)
        
        self.assertFalse(lat_result['valid'])
        self.assertFalse(lon_result['valid'])
        self.assertIn('latitude', lat_result['errors'])
        self.assertIn('longitude', lon_result['errors'])
    
    def test_soil_moisture_validation(self):
        """Test soil moisture validation"""
        # Test invalid moisture values
        invalid_moisture = {'soil_moisture_percent': 150.0}  # > 100%
        negative_moisture = {'soil_moisture_percent': -10.0}  # < 0%
        
        high_result = validate_spatial_data(invalid_moisture)
        low_result = validate_spatial_data(negative_moisture)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('soil_moisture_percent', high_result['errors'])
        self.assertIn('soil_moisture_percent', low_result['errors'])
    
    def test_soil_ph_validation(self):
        """Test soil pH validation"""
        # Test invalid pH values
        invalid_ph = {'soil_ph': 20.0}  # > 14
        negative_ph = {'soil_ph': -5.0}  # < 0
        
        high_result = validate_spatial_data(invalid_ph)
        low_result = validate_spatial_data(negative_ph)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('soil_ph', high_result['errors'])
        self.assertIn('soil_ph', low_result['errors'])
    
    def test_water_stress_validation(self):
        """Test water stress validation"""
        # Test invalid water stress values
        invalid_stress = {'water_stress': 2.0}  # > 1
        negative_stress = {'water_stress': -0.5}  # < 0
        
        high_result = validate_spatial_data(invalid_stress)
        low_result = validate_spatial_data(negative_stress)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('water_stress', high_result['errors'])
        self.assertIn('water_stress', low_result['errors'])
    
    def test_crop_stage_validation(self):
        """Test crop stage validation"""
        # Test invalid crop stage
        invalid_stage = {'crop_stage': 'invalid_stage'}
        
        result = validate_spatial_data(invalid_stage)
        self.assertFalse(result['valid'])
        self.assertIn('crop_stage', result['errors'])
    
    def test_disease_risk_validation(self):
        """Test disease risk validation"""
        # Test invalid disease risk values
        invalid_risk = {'disease_risk_fungal': 150.0}  # > 100%
        negative_risk = {'disease_risk_bacterial': -10.0}  # < 0%
        
        high_result = validate_spatial_data(invalid_risk)
        low_result = validate_spatial_data(negative_risk)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('disease_risk_fungal', high_result['errors'])
        self.assertIn('disease_risk_bacterial', low_result['errors'])
    
    def test_ndvi_validation(self):
        """Test NDVI validation"""
        # Test invalid NDVI values
        invalid_ndvi = {'ndvi': 2.0}  # > 1
        negative_ndvi = {'ndvi': -0.5}  # < -1
        
        high_result = validate_spatial_data(invalid_ndvi)
        low_result = validate_spatial_data(negative_ndvi)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('ndvi', high_result['errors'])
        self.assertIn('ndvi', low_result['errors'])

class TestEconomicDataValidation(unittest.TestCase):
    """Test economic data validation"""
    
    def test_valid_economic_data(self):
        """Test valid economic data passes validation"""
        valid_data = {
            'operation_type': 'irrigation',
            'grid_x': 5,
            'grid_y': 3,
            'area_hectares': 0.0625,
            'cost_per_hectare': 15.0,
            'total_cost': 0.9375,
            'expected_benefit': 2.5,
            'roi_percentage': 166.7,
            'decision_confidence': 0.85,
            'autonomous_action': False,
            'timestamp': datetime.now().isoformat()
        }
        
        result = validate_economic_data(valid_data)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_operation_type_validation(self):
        """Test operation type validation"""
        # Test invalid operation type
        invalid_operation = {'operation_type': 'invalid_operation'}
        
        result = validate_economic_data(invalid_operation)
        self.assertFalse(result['valid'])
        self.assertIn('operation_type', result['errors'])
    
    def test_cost_validation(self):
        """Test cost validation"""
        # Test negative costs
        negative_cost = {'cost_per_hectare': -15.0, 'total_cost': -0.9375}
        
        result = validate_economic_data(negative_cost)
        self.assertFalse(result['valid'])
        self.assertIn('cost_per_hectare', result['errors'])
        self.assertIn('total_cost', result['errors'])
    
    def test_roi_validation(self):
        """Test ROI validation"""
        # Test extreme ROI values
        extreme_roi = {'type': 'irrigation', 'roi_percentage': 10000.0, 'total_cost': 100.0, 'timestamp': '2023-01-01T00:00:00'}  # Unrealistic ROI
        negative_roi = {'type': 'irrigation', 'roi_percentage': -50.0, 'total_cost': 100.0, 'timestamp': '2023-01-01T00:00:00'}  # Negative ROI
        
        high_result = validate_economic_data(extreme_roi)
        low_result = validate_economic_data(negative_roi)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('roi_percentage', high_result['errors'])
        self.assertIn('roi_percentage', low_result['errors'])
    
    def test_confidence_validation(self):
        """Test confidence validation"""
        # Test invalid confidence values
        invalid_confidence = {'decision_confidence': 2.0}  # > 1
        negative_confidence = {'decision_confidence': -0.5}  # < 0
        
        high_result = validate_economic_data(invalid_confidence)
        low_result = validate_economic_data(negative_confidence)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('decision_confidence', high_result['errors'])
        self.assertIn('decision_confidence', low_result['errors'])
    
    def test_area_validation(self):
        """Test area validation"""
        # Test negative area
        negative_area = {'area_hectares': -0.1}
        
        result = validate_economic_data(negative_area)
        self.assertFalse(result['valid'])
        self.assertIn('area_hectares', result['errors'])

class TestSensorDataValidation(unittest.TestCase):
    """Test sensor data validation"""
    
    def test_valid_sensor_data(self):
        """Test valid sensor data passes validation"""
        valid_data = {
            'sensor_id': 'sensor_001',
            'sensor_type': 'soil_moisture',
            'grid_x': 5,
            'grid_y': 3,
            'value': 65.0,
            'unit': '%',
            'quality_score': 0.95,
            'timestamp': datetime.now().isoformat()
        }
        
        result = validate_sensor_data(valid_data)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_sensor_id_validation(self):
        """Test sensor ID validation"""
        # Test empty sensor ID
        empty_id = {'sensor_id': ''}
        
        result = validate_sensor_data(empty_id)
        self.assertFalse(result['valid'])
        self.assertIn('sensor_id', result['errors'])
    
    def test_sensor_type_validation(self):
        """Test sensor type validation"""
        # Test invalid sensor type
        invalid_type = {'sensor_type': 'invalid_type'}
        
        result = validate_sensor_data(invalid_type)
        self.assertFalse(result['valid'])
        self.assertIn('sensor_type', result['errors'])
    
    def test_value_validation(self):
        """Test sensor value validation"""
        # Test NaN or infinite values
        nan_value = {'value': float('nan')}
        inf_value = {'value': float('inf')}
        
        nan_result = validate_sensor_data(nan_value)
        inf_result = validate_sensor_data(inf_value)
        
        self.assertFalse(nan_result['valid'])
        self.assertFalse(inf_result['valid'])
        self.assertIn('value', nan_result['errors'])
        self.assertIn('value', inf_result['errors'])
    
    def test_quality_score_validation(self):
        """Test quality score validation"""
        # Test invalid quality scores
        invalid_quality = {'quality_score': 2.0}  # > 1
        negative_quality = {'quality_score': -0.5}  # < 0
        
        high_result = validate_sensor_data(invalid_quality)
        low_result = validate_sensor_data(negative_quality)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('quality_score', high_result['errors'])
        self.assertIn('quality_score', low_result['errors'])

class TestAutonomousActionValidation(unittest.TestCase):
    """Test autonomous action validation"""
    
    def test_valid_autonomous_action(self):
        """Test valid autonomous action passes validation"""
        valid_action = {
            'operation_type': 'irrigation',
            'grid_x': 5,
            'grid_y': 3,
            'execute': True,
            'confidence': 0.85,
            'roi_analysis': {
                'roi_percentage': 25.0,
                'total_cost': 15.0,
                'expected_benefit': 18.75,
                'payback_days': 45,
                'risk_score': 0.3
            },
            'trigger_reason': 'High water stress detected',
            'urgency': 'high',
            'timestamp': datetime.now().isoformat()
        }
        
        result = validate_autonomous_action(valid_action)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_operation_type_validation(self):
        """Test operation type validation"""
        # Test invalid operation type
        invalid_operation = {'operation_type': 'invalid_operation'}
        
        result = validate_autonomous_action(invalid_operation)
        self.assertFalse(result['valid'])
        self.assertIn('operation_type', result['errors'])
    
    def test_confidence_validation(self):
        """Test confidence validation"""
        # Test invalid confidence values
        invalid_confidence = {'confidence': 2.0}  # > 1
        negative_confidence = {'confidence': -0.5}  # < 0
        
        high_result = validate_autonomous_action(invalid_confidence)
        low_result = validate_autonomous_action(negative_confidence)
        
        self.assertFalse(high_result['valid'])
        self.assertFalse(low_result['valid'])
        self.assertIn('confidence', high_result['errors'])
        self.assertIn('confidence', low_result['errors'])
    
    def test_urgency_validation(self):
        """Test urgency validation"""
        # Test invalid urgency
        invalid_urgency = {'urgency': 'invalid_urgency'}
        
        result = validate_autonomous_action(invalid_urgency)
        self.assertFalse(result['valid'])
        self.assertIn('urgency', result['errors'])
    
    def test_roi_analysis_validation(self):
        """Test ROI analysis validation"""
        # Test missing ROI analysis
        missing_roi = {
            'operation_type': 'irrigation',
            'type': 'irrigation',
            'total_cost': 100.0,
            'roi_percentage': 25.0,
            'timestamp': '2023-01-01T00:00:00',
            'autonomous_action': True
        }
        
        result = validate_autonomous_action(missing_roi)
        self.assertFalse(result['valid'])
        self.assertIn('roi_analysis', result['errors'])

class TestDatabaseRecordValidation(unittest.TestCase):
    """Test database record validation"""
    
    def test_valid_database_record(self):
        """Test valid database record passes validation"""
        valid_record = {
            'id': 1,
            'timestamp': datetime.now().isoformat(),
            'grid_x': 5,
            'grid_y': 3,
            'latitude': 33.5899,
            'longitude': -7.6039,
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0,
            'wind_speed_10m': 2.0,
            'solar_radiation': 800.0,
            'soil_moisture_percent': 65.0,
            'soil_temperature': 22.0,
            'soil_ph': 6.8,
            'soil_ec': 1.2,
            'water_stress': 0.3,
            'gdd_accumulated': 500.0,
            'crop_stage': 'vegetative',
            'disease_risk_fungal': 30.0,
            'disease_risk_bacterial': 25.0,
            'yield_prediction': 3500.0,
            'ndvi': 0.7,
            'created_at': datetime.now().isoformat()
        }
        
        result = validate_database_record(valid_record)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_primary_key_validation(self):
        """Test primary key validation"""
        # Test negative ID
        negative_id = {'id': -1}
        
        result = validate_database_record(negative_id)
        self.assertFalse(result['valid'])
        self.assertIn('id', result['errors'])
    
    def test_timestamp_validation(self):
        """Test timestamp validation"""
        # Test invalid timestamp format
        invalid_timestamp = {'timestamp': 'invalid_timestamp'}
        
        result = validate_database_record(invalid_timestamp)
        self.assertFalse(result['valid'])
        self.assertIn('timestamp', result['errors'])
    
    def test_foreign_key_validation(self):
        """Test foreign key validation"""
        # Test negative grid coordinates
        negative_coords = {'grid_x': -1, 'grid_y': -5}
        
        result = validate_database_record(negative_coords)
        self.assertFalse(result['valid'])
        self.assertIn('grid_coordinates', result['errors'])

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)
