"""
Data Validation Module
Provides comprehensive data validation for farm data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import json

class DataValidator:
    """Comprehensive data validation for farm data"""
    
    def __init__(self):
        self.validation_rules = self._initialize_validation_rules()
        self.validation_results = {}
    
    def _initialize_validation_rules(self) -> Dict[str, Dict]:
        """Initialize validation rules for different data types"""
        return {
            'weather_data': {
                'temperature_2m': {'min': -50, 'max': 60, 'type': float, 'required': True},
                'relative_humidity_2m': {'min': 0, 'max': 100, 'type': float, 'required': True},
                'precipitation': {'min': 0, 'max': 200, 'type': float, 'required': True},
                'wind_speed_10m': {'min': 0, 'max': 50, 'type': float, 'required': True},
                'solar_radiation': {'min': 0, 'max': 1500, 'type': float, 'required': False},
                'shortwave_radiation': {'min': 0, 'max': 1500, 'type': float, 'required': False},
                'dew_point_2m': {'min': -50, 'max': 50, 'type': float, 'required': False},
                'wind_direction_10m': {'min': 0, 'max': 360, 'type': float, 'required': False},
                'wind_gusts_10m': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'weather_code': {'min': 0, 'max': 100, 'type': int, 'required': False},
                'time': {'type': str, 'required': False}
            },
            'soil_data': {
                'soil_moisture_percent': {'min': 0, 'max': 100, 'type': float, 'required': True},
                'soil_temperature': {'min': -10, 'max': 50, 'type': float, 'required': True},
                'soil_ph': {'min': 3, 'max': 10, 'type': float, 'required': True},
                'soil_ec': {'min': 0, 'max': 10, 'type': float, 'required': True}
            },
            'crop_data': {
                'gdd_accumulated': {'min': 0, 'max': 5000, 'type': float, 'required': True},
                'yield_prediction': {'min': 0, 'max': 20000, 'type': float, 'required': True},
                'ndvi': {'min': 0, 'max': 1, 'type': float, 'required': True}
            },
            'spatial_data': {
                'grid_x': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'grid_y': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'latitude': {'min': -90, 'max': 90, 'type': float, 'required': False},
                'longitude': {'min': -180, 'max': 180, 'type': float, 'required': False},
                'soil_moisture_percent': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'soil_temperature': {'min': -10, 'max': 50, 'type': float, 'required': False},
                'soil_ph': {'min': 0, 'max': 14, 'type': float, 'required': False},
                'soil_ec': {'min': 0, 'max': 10, 'type': float, 'required': False},
                'water_stress': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'gdd_accumulated': {'min': 0, 'max': 5000, 'type': float, 'required': False},
                'crop_stage': {'values': ['germination', 'vegetative', 'flowering', 'fruiting', 'maturity', 'harvest'], 'type': str, 'required': False},
                'disease_risk_fungal': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'disease_risk_bacterial': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'yield_prediction': {'min': 0, 'max': 20000, 'type': float, 'required': False},
                'ndvi': {'min': 0, 'max': 1, 'type': float, 'required': False}
            },
            'economic_data': {
                'type': {'values': ['irrigation', 'fertilizer_n', 'fertilizer_p', 'pesticide_fungal', 'pesticide_bacterial'], 'type': str, 'required': True},
                'operation_type': {'values': ['irrigation', 'fertilizer_n', 'fertilizer_p', 'pesticide_fungal', 'pesticide_bacterial'], 'type': str, 'required': False},
                'grid_x': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'grid_y': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'area_hectares': {'min': 0, 'max': 1000, 'type': float, 'required': False},
                'cost_per_hectare': {'min': 0, 'max': 10000, 'type': float, 'required': False},
                'total_cost': {'min': 0, 'max': 1000000, 'type': float, 'required': True},
                'expected_benefit': {'min': 0, 'max': 1000000, 'type': float, 'required': False},
                'roi_percentage': {'min': 0, 'max': 1000, 'type': float, 'required': True},
                'decision_confidence': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'confidence': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'autonomous_action': {'type': bool, 'required': False},
                'execute': {'type': bool, 'required': False},
                'roi_analysis': {'type': dict, 'required': False},
                'trigger_reason': {'type': str, 'required': False},
                'urgency': {'values': ['low', 'medium', 'high', 'critical'], 'type': str, 'required': False},
                'timestamp': {'type': str, 'required': True}
            },
            'sensor_data': {
                'sensor_id': {'type': str, 'required': False},
                'sensor_type': {'values': ['soil_moisture', 'temperature', 'humidity', 'ph', 'ec', 'wind', 'rain'], 'type': str, 'required': False},
                'grid_x': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'grid_y': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'value': {'type': float, 'required': False},
                'unit': {'type': str, 'required': False},
                'quality_score': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'timestamp': {'type': str, 'required': False}
            },
            'database_record': {
                'id': {'min': 0, 'max': 1000000, 'type': int, 'required': False},
                'timestamp': {'type': str, 'required': False},
                'grid_x': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'grid_y': {'min': 0, 'max': 1000, 'type': int, 'required': False},
                'latitude': {'min': -90, 'max': 90, 'type': float, 'required': False},
                'longitude': {'min': -180, 'max': 180, 'type': float, 'required': False},
                'temperature_2m': {'min': -50, 'max': 60, 'type': float, 'required': False},
                'relative_humidity_2m': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'precipitation': {'min': 0, 'max': 200, 'type': float, 'required': False},
                'wind_speed_10m': {'min': 0, 'max': 50, 'type': float, 'required': False},
                'solar_radiation': {'min': 0, 'max': 1500, 'type': float, 'required': False},
                'soil_moisture_percent': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'soil_temperature': {'min': -10, 'max': 50, 'type': float, 'required': False},
                'soil_ph': {'min': 0, 'max': 14, 'type': float, 'required': False},
                'soil_ec': {'min': 0, 'max': 10, 'type': float, 'required': False},
                'water_stress': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'gdd_accumulated': {'min': 0, 'max': 5000, 'type': float, 'required': False},
                'crop_stage': {'values': ['germination', 'vegetative', 'flowering', 'fruiting', 'maturity', 'harvest'], 'type': str, 'required': False},
                'disease_risk_fungal': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'disease_risk_bacterial': {'min': 0, 'max': 100, 'type': float, 'required': False},
                'yield_prediction': {'min': 0, 'max': 20000, 'type': float, 'required': False},
                'ndvi': {'min': 0, 'max': 1, 'type': float, 'required': False},
                'created_at': {'type': str, 'required': False}
            }
        }
    
    def validate_weather_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate weather data"""
        return self._validate_data(data, 'weather_data')
    
    def validate_soil_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate soil data"""
        return self._validate_data(data, 'soil_data')
    
    def validate_crop_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate crop data"""
        return self._validate_data(data, 'crop_data')
    
    def _validate_data(self, data: Dict[str, Any], data_type: str) -> Dict[str, Any]:
        """Generic data validation"""
        rules = self.validation_rules.get(data_type, {})
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'validated_fields': 0,
            'total_fields': len(rules)
        }
        
        # Check for missing required fields
        missing_fields = []
        for field, rule in rules.items():
            if rule.get('required', True) and field not in data:
                missing_fields.append(field)
        
        if missing_fields:
            validation_result['errors'].append('missing_fields')
            validation_result['valid'] = False
        
        for field, rule in rules.items():
            if field in data:
                validation_result['validated_fields'] += 1
                
                # Type validation
                if not isinstance(data[field], rule['type']):
                    validation_result['errors'].append('type_errors')
                    validation_result['valid'] = False
                    continue
                
                # Special validation for NaN and infinite values
                if rule['type'] in [int, float]:
                    if isinstance(data[field], float) and (np.isnan(data[field]) or np.isinf(data[field])):
                        validation_result['errors'].append(field)
                        validation_result['valid'] = False
                        continue
                
                # Range validation
                if 'min' in rule and 'max' in rule and rule['type'] in [int, float]:
                    if data[field] < rule['min']:
                        validation_result['errors'].append(field)
                        validation_result['valid'] = False
                    elif data[field] > rule['max']:
                        validation_result['errors'].append(field)
                        validation_result['valid'] = False
        
                # Special handling for grid coordinates
                if field in ['grid_x', 'grid_y'] and field in validation_result['errors']:
                    if 'grid_coordinates' not in validation_result['errors']:
                        validation_result['errors'].append('grid_coordinates')
                
                # Enum validation
                if 'values' in rule:
                    if data[field] not in rule['values']:
                        validation_result['errors'].append(field)
                        validation_result['valid'] = False
        
                # String validation for empty strings
                if rule['type'] == str and data[field] == '':
                    validation_result['errors'].append(field)
                    validation_result['valid'] = False
        
        return validation_result
    
    def validate_spatial_data(self, data: Dict[str, Any], grid_x: int = 0, grid_y: int = 0) -> Dict[str, Any]:
        """Validate spatial farm data"""
        # Use spatial_data rules for validation
        return self._validate_data(data, 'spatial_data')
    
    def validate_economic_operation(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Validate economic operation data"""
        # Handle field name mapping: operation_type -> type
        operation_copy = operation.copy()
        if 'operation_type' in operation_copy and 'type' not in operation_copy:
            operation_copy['type'] = operation_copy['operation_type']
        
        # Handle nested ROI analysis fields
        if 'roi_analysis' in operation_copy and isinstance(operation_copy['roi_analysis'], dict):
            roi_analysis = operation_copy['roi_analysis']
            if 'total_cost' in roi_analysis and 'total_cost' not in operation_copy:
                operation_copy['total_cost'] = roi_analysis['total_cost']
            if 'roi_percentage' in roi_analysis and 'roi_percentage' not in operation_copy:
                operation_copy['roi_percentage'] = roi_analysis['roi_percentage']
        
        # Use economic_data rules for validation
        result = self._validate_data(operation_copy, 'economic_data')
        
        # Special handling for missing ROI analysis in autonomous actions
        # Only require ROI analysis if this is specifically an autonomous action
        if ('operation_type' in operation and 'roi_analysis' not in operation and 
            'roi_analysis' not in result['errors'] and 
            operation.get('autonomous_action', False)):
            result['errors'].append('roi_analysis')
            result['valid'] = False
        
        return result
    
    def validate_data_quality(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall data quality"""
        quality_score = 100
        issues = []
        
        # Check for missing values
        missing_fields = [k for k, v in data.items() if v is None or (isinstance(v, str) and v.strip() == '')]
        if missing_fields:
            quality_score -= len(missing_fields) * 5
            issues.append(f"Missing values in fields: {missing_fields}")
        
        # Check for outliers
        numeric_fields = {k: v for k, v in data.items() if isinstance(v, (int, float))}
        for field, value in numeric_fields.items():
            if field in self.validation_rules.get('weather_data', {}):
                rule = self.validation_rules['weather_data'][field]
                if value < rule['min'] or value > rule['max']:
                    quality_score -= 10
                    issues.append(f"Outlier in {field}: {value}")
        
        # Check data consistency
        if 'soil_moisture_percent' in data and 'water_stress' in data:
            moisture = data['soil_moisture_percent']
            stress = data['water_stress']
            if moisture > 80 and stress > 0.5:
                quality_score -= 5
                issues.append("Inconsistent moisture and water stress values")
        
        return {
            'quality_score': max(0, quality_score),
            'issues': issues,
            'quality_level': 'excellent' if quality_score >= 90 else 'good' if quality_score >= 70 else 'fair' if quality_score >= 50 else 'poor'
        }
    
    def validate_historical_data(self, data_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate historical data series"""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'data_points': len(data_list),
            'time_series_issues': []
        }
        
        if not data_list:
            validation_result['errors'].append("Empty data list")
            validation_result['valid'] = False
            return validation_result
        
        # Check for consistent field structure
        first_record_fields = set(data_list[0].keys())
        for i, record in enumerate(data_list[1:], 1):
            current_fields = set(record.keys())
            if current_fields != first_record_fields:
                validation_result['warnings'].append(f"Field structure inconsistency at record {i}")
        
        # Check for temporal consistency
        timestamps = []
        for record in data_list:
            if 'timestamp' in record:
                try:
                    if isinstance(record['timestamp'], str):
                        ts = datetime.fromisoformat(record['timestamp'].replace('Z', '+00:00'))
                    else:
                        ts = record['timestamp']
                    timestamps.append(ts)
                except ValueError:
                    validation_result['errors'].append(f"Invalid timestamp in record {len(timestamps)}")
                    validation_result['valid'] = False
        
        # Check for temporal gaps
        if len(timestamps) > 1:
            timestamps.sort()
            for i in range(1, len(timestamps)):
                gap = timestamps[i] - timestamps[i-1]
                if gap > timedelta(hours=2):  # More than 2 hours gap
                    validation_result['time_series_issues'].append(f"Large time gap: {gap}")
        
        return validation_result

# Convenience functions for backward compatibility
def validate_weather_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate weather data"""
    validator = DataValidator()
    return validator.validate_weather_data(data)

def validate_soil_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate soil data"""
    validator = DataValidator()
    return validator.validate_soil_data(data)

def validate_crop_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate crop data"""
    validator = DataValidator()
    return validator.validate_crop_data(data)

def validate_spatial_data(data: Dict[str, Any], grid_x: int = 0, grid_y: int = 0) -> Dict[str, Any]:
    """Validate spatial farm data"""
    validator = DataValidator()
    return validator.validate_spatial_data(data, grid_x, grid_y)

def validate_economic_operation(operation: Dict[str, Any]) -> Dict[str, Any]:
    """Validate economic operation data"""
    validator = DataValidator()
    return validator.validate_economic_operation(operation)

def validate_data_quality(data: Dict[str, Any]) -> Dict[str, Any]:
    """Assess overall data quality"""
    validator = DataValidator()
    return validator.validate_data_quality(data)

def validate_historical_data(data_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate historical data series"""
    validator = DataValidator()
    return validator.validate_historical_data(data_list)

def validate_economic_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate economic data (alias for economic operation validation)"""
    return validate_economic_operation(data)

def validate_sensor_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate sensor data"""
    validator = DataValidator()
    return validator._validate_data(data, 'sensor_data')

def validate_autonomous_action(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate autonomous action data (alias for economic operation validation)"""
    # Handle field name mapping: operation_type -> type
    if 'operation_type' in data and 'type' not in data:
        data = data.copy()
        data['type'] = data['operation_type']
    
    return validate_economic_operation(data)

def validate_database_record(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate database record data"""
    validator = DataValidator()
    result = validator._validate_data(data, 'database_record')
    
    # Additional timestamp format validation
    if 'timestamp' in data:
        try:
            if isinstance(data['timestamp'], str):
                datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
            else:
                result['warnings'].append("Timestamp should be ISO format string")
        except ValueError:
            result['errors'].append('timestamp')
            result['valid'] = False
    
    return result

if __name__ == "__main__":
    # Test the data validator
    print("Testing Data Validator...")
    
    # Test weather data validation
    weather_data = {
        'temperature_2m': 25.5,
        'relative_humidity_2m': 65.0,
        'precipitation': 5.2,
        'wind_speed_10m': 3.1,
        'solar_radiation': 800.0
    }
    
    result = validate_weather_data(weather_data)
    print(f"Weather data validation: {result}")
    
    # Test soil data validation
    soil_data = {
        'soil_moisture_percent': 75.0,
        'soil_temperature': 22.0,
        'soil_ph': 6.5,
        'soil_ec': 1.2
    }
    
    result = validate_soil_data(soil_data)
    print(f"Soil data validation: {result}")
    
    # Test data quality assessment
    quality_result = validate_data_quality(weather_data)
    print(f"Data quality: {quality_result}")