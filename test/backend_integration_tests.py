"""
Integration Tests for API Endpoints
Tests complete API functionality with Flask test client
"""

import unittest
import sys
import os
import json
import time
from datetime import datetime
from unittest.mock import patch, MagicMock

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Import Flask app
from enhanced_weather_api import app

class TestAPIEndpoints(unittest.TestCase):
    """Integration tests for API endpoints"""
    
    def setUp(self):
        """Set up test client"""
        self.app = app.test_client()
        self.app.testing = True
    
    def test_current_farm_data_endpoint(self):
        """Test /api/farm/current endpoint"""
        with patch('enhanced_weather_api.current_farm_data', {
                'temperature_2m': 25.0,
                'relative_humidity_2m': 60.0,
                'precipitation': 5.0,
                'avg_moisture_percent': 65.0,
                'autonomous_actions': [],
                'economic_summary': {'total_investment': 0, 'average_roi': 0},
                'sync_results': {'sync_quality_score': 85.0},
                'twin_status': {'autonomous_capability': 'active'}
            }):
            
            response = self.app.get('/api/farm/current')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('temperature_2m', data)
            self.assertIn('avg_moisture_percent', data)
            self.assertIn('autonomous_actions', data)
            self.assertIn('economic_summary', data)
            self.assertIn('sync_results', data)
            self.assertIn('twin_status', data)
            
            # Check data types
            self.assertIsInstance(data['temperature_2m'], (int, float))
            self.assertIsInstance(data['avg_moisture_percent'], (int, float))
            self.assertIsInstance(data['autonomous_actions'], list)
            self.assertIsInstance(data['economic_summary'], dict)
    
    def test_current_farm_data_no_data(self):
        """Test /api/farm/current when no data available"""
        with patch('enhanced_weather_api.current_farm_data', None):
            response = self.app.get('/api/farm/current')
            
            # Should return 200 with default data, not 503
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Should have default data structure
            self.assertIn('timestamp', data)
            self.assertIn('temperature_2m', data)
    
    def test_autonomous_status_endpoint(self):
        """Test /api/farm/autonomous endpoint"""
        with patch('enhanced_weather_api.current_farm_data', {
                'autonomous_actions': [
                    {
                        'operation_type': 'irrigation',
                        'grid_x': 0,
                        'grid_y': 0,
                        'execute': True,
                        'confidence': 0.85,
                        'roi_analysis': {'roi_percentage': 25.0}
                    }
                ],
                'economic_summary': {
                    'total_operations': 1,
                    'total_investment': 15.0,
                    'expected_returns': 18.75,
                    'average_roi': 25.0,
                    'high_confidence_actions': 1
                },
                'sync_results': {'sync_quality_score': 85.0},
                'twin_status': {'autonomous_capability': 'active'},
                'seasonal_performance': {'total_autonomous_actions': 1},
                'spatial_metrics': {'grid_resolution_m': 50}
            }):
            
            response = self.app.get('/api/farm/autonomous')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('autonomous_actions', data)
            self.assertIn('economic_summary', data)
            self.assertIn('sync_results', data)
            self.assertIn('twin_status', data)
            self.assertIn('seasonal_performance', data)
            self.assertIn('spatial_metrics', data)
            
            # Check autonomous actions
            self.assertIsInstance(data['autonomous_actions'], list)
            if len(data['autonomous_actions']) > 0:
                action = data['autonomous_actions'][0]
                self.assertIn('operation_type', action)
                self.assertIn('execute', action)
                self.assertIn('confidence', action)
                self.assertIn('roi_analysis', action)
    
    def test_spatial_heatmap_endpoint(self):
        """Test /api/farm/spatial/heatmap endpoint"""
        with patch('enhanced_weather_api.autonomous_farm_twin') as mock_twin:
            # Mock spatial model
            mock_spatial_model = MagicMock()
            mock_spatial_model.grid_x_count = 2
            mock_spatial_model.grid_y_count = 2
            mock_spatial_model.grid_resolution = 50
            mock_spatial_model.soil_properties = {
                (0, 0): {'ph': 6.8, 'organic_matter': 0.025, 'field_capacity': 0.35},
                (0, 1): {'ph': 7.0, 'organic_matter': 0.030, 'field_capacity': 0.40},
                (1, 0): {'ph': 6.5, 'organic_matter': 0.020, 'field_capacity': 0.30},
                (1, 1): {'ph': 7.2, 'organic_matter': 0.035, 'field_capacity': 0.45}
            }
            mock_spatial_model.soil_state = {
                (0, 0): {'moisture_content': 0.25, 'temperature': 22.0},
                (0, 1): {'moisture_content': 0.30, 'temperature': 23.0},
                (1, 0): {'moisture_content': 0.20, 'temperature': 21.0},
                (1, 1): {'moisture_content': 0.35, 'temperature': 24.0}
            }
            mock_spatial_model.soil_types = {
                (0, 0): 'loam',
                (0, 1): 'clay_loam',
                (1, 0): 'sandy_loam',
                (1, 1): 'clay'
            }
            # Create custom dict-like objects that support __getitem__
            class MockDict(dict):
                def __getitem__(self, key):
                    return super().__getitem__(key)
            
            mock_spatial_model.soil_properties = MockDict(mock_spatial_model.soil_properties)
            mock_spatial_model.soil_state = MockDict(mock_spatial_model.soil_state)
            mock_spatial_model.soil_types = MockDict(mock_spatial_model.soil_types)
            
            mock_twin.spatial_model = mock_spatial_model
            
            response = self.app.get('/api/farm/spatial/heatmap')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('grid_resolution_m', data)
            self.assertIn('grid_dimensions', data)
            self.assertIn('heatmap_data', data)
            
            # Check grid dimensions
            self.assertEqual(data['grid_resolution_m'], 50)
            self.assertEqual(data['grid_dimensions']['x_count'], 2)
            self.assertEqual(data['grid_dimensions']['y_count'], 2)
            
            # Check heatmap data
            self.assertIsInstance(data['heatmap_data'], list)
            self.assertEqual(len(data['heatmap_data']), 4)  # 2x2 grid
            
            for cell in data['heatmap_data']:
                self.assertIn('grid_x', cell)
                self.assertIn('grid_y', cell)
                self.assertIn('moisture_percent', cell)
                self.assertIn('soil_type', cell)
                self.assertIn('temperature', cell)
                self.assertIn('ph', cell)
                self.assertIn('organic_matter', cell)
                
                # Check value ranges
                self.assertGreaterEqual(cell['moisture_percent'], 0)
                self.assertLessEqual(cell['moisture_percent'], 100)
                self.assertGreaterEqual(cell['temperature'], -50)
                self.assertLessEqual(cell['temperature'], 100)
                self.assertGreaterEqual(cell['ph'], 0)
                self.assertLessEqual(cell['ph'], 14)
    
    def test_economic_optimization_endpoint(self):
        """Test /api/farm/economic/optimization endpoint"""
        with patch('enhanced_weather_api.current_farm_data') as mock_data, \
             patch('enhanced_weather_api.autonomous_farm_twin') as mock_twin:
            
            mock_data.return_value = {
                'water_stress': 0.6,
                'disease_risk_fungal': 70,
                'crop_stage': 'vegetative'
            }
            
            # Mock economic optimizer
            mock_optimizer = MagicMock()
            mock_optimizer.calculate_operation_roi.return_value = {
                'roi_percentage': 35.0,
                'total_cost': 15.0,
                'expected_benefit': 20.25,
                'payback_days': 45
            }
            mock_twin.economic_optimizer = mock_optimizer
            mock_twin.spatial_model.grid_x_count = 2
            mock_twin.spatial_model.grid_y_count = 2
            
            response = self.app.get('/api/farm/economic/optimization')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('optimization_plan', data)
            self.assertIn('total_potential_investment', data)
            self.assertIn('total_expected_returns', data)
            self.assertIn('average_roi', data)
            
            # Check optimization plan
            self.assertIsInstance(data['optimization_plan'], list)
            
            if len(data['optimization_plan']) > 0:
                plan_item = data['optimization_plan'][0]
                self.assertIn('operation', plan_item)
                self.assertIn('grid_x', plan_item)
                self.assertIn('grid_y', plan_item)
                self.assertIn('roi_percentage', plan_item)
                self.assertIn('total_cost', plan_item)
                self.assertIn('expected_benefit', plan_item)
                self.assertIn('payback_days', plan_item)
                self.assertIn('priority', plan_item)
    
    def test_digital_twin_sync_endpoint(self):
        """Test /api/farm/digital-twin/sync endpoint"""
        with patch('enhanced_weather_api.current_farm_data', {
                'sync_results': {
                    'sensors_checked': 10,
                    'deviations_found': 2,
                    'corrections_applied': 2,
                    'sync_quality_score': 85.0
                },
                'twin_status': {
                    'sync_quality': 85.0,
                    'last_sync': datetime.now().isoformat(),
                    'autonomous_capability': 'active'
                }
            }):
            
            response = self.app.get('/api/farm/digital-twin/sync')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('sync_status', data)
            self.assertIn('twin_status', data)
            self.assertIn('sync_health', data)
            self.assertIn('digital_twin_capabilities', data)
            
            # Check sync health
            sync_health = data['sync_health']
            self.assertIn('overall_health', sync_health)
            self.assertIn('sync_frequency', sync_health)
            self.assertIn('last_sync', sync_health)
            self.assertIn('sensors_online', sync_health)
            self.assertIn('deviation_rate', sync_health)
            self.assertIn('correction_rate', sync_health)
            
            # Check digital twin capabilities
            capabilities = data['digital_twin_capabilities']
            self.assertIn('autonomous_decision_making', capabilities)
            self.assertIn('economic_optimization', capabilities)
            self.assertIn('spatial_modeling', capabilities)
            self.assertIn('real_time_sync', capabilities)
            self.assertIn('predictive_analytics', capabilities)
            self.assertIn('machine_learning', capabilities)
    
    def test_decisions_history_endpoint(self):
        """Test /api/farm/decisions/history endpoint"""
        with patch('enhanced_weather_api.autonomous_farm_twin') as mock_twin:
            # Mock decision log
            mock_decision_engine = MagicMock()
            mock_decision_engine.decision_log = [
                {
                    'operation_type': 'irrigation',
                    'grid_x': 0,
                    'grid_y': 0,
                    'execute': True,
                    'confidence': 0.85,
                    'roi_analysis': {'roi_percentage': 25.0},
                    'timestamp': datetime.now().isoformat()
                },
                {
                    'operation_type': 'fertilizer_n',
                    'grid_x': 1,
                    'grid_y': 1,
                    'execute': False,
                    'confidence': 0.65,
                    'roi_analysis': {'roi_percentage': 12.0},
                    'timestamp': datetime.now().isoformat()
                }
            ]
            mock_twin.decision_engine = mock_decision_engine
            
            response = self.app.get('/api/farm/decisions/history')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('decision_summary', data)
            self.assertIn('operation_statistics', data)
            self.assertIn('recent_decisions', data)
            self.assertIn('performance_trends', data)
            
            # Check decision summary
            summary = data['decision_summary']
            self.assertIn('total_decisions_evaluated', summary)
            self.assertIn('decisions_executed', summary)
            self.assertIn('execution_rate', summary)
            self.assertIn('high_confidence_rate', summary)
            self.assertIn('average_confidence', summary)
            
            # Check operation statistics
            op_stats = data['operation_statistics']
            self.assertIn('irrigation', op_stats)
            self.assertIn('fertilizer_n', op_stats)
            
            # Check recent decisions
            self.assertIsInstance(data['recent_decisions'], list)
            if len(data['recent_decisions']) > 0:
                decision = data['recent_decisions'][0]
                self.assertIn('operation_type', decision)
                self.assertIn('execute', decision)
                self.assertIn('confidence', decision)
                self.assertIn('roi_analysis', decision)
    
    def test_yield_forecast_endpoint(self):
        """Test /api/farm/predictions/yield-forecast endpoint"""
        with patch('enhanced_weather_api.current_farm_data', {
                'yield_prediction_kg_ha': 3000,
                'crop_stage': 'vegetative',
                'gdd_accumulated': 500
            }):
            
            response = self.app.get('/api/farm/predictions/yield-forecast')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('forecast_scenarios', data)
            self.assertIn('confidence_intervals', data)
            self.assertIn('risk_assessment', data)
            self.assertIn('improvement_opportunities', data)
            
            # Check forecast scenarios
            scenarios = data['forecast_scenarios']
            self.assertIn('base_case', scenarios)
            self.assertIn('optimistic', scenarios)
            self.assertIn('pessimistic', scenarios)
            
            # Check confidence intervals
            intervals = data['confidence_intervals']
            # The API returns percentage-based intervals like '80%', '90%', '95%'
            self.assertIn('80%', intervals)
            self.assertIn('90%', intervals)
            self.assertIn('95%', intervals)
            
            # Check risk assessment
            risk = data['risk_assessment']
            self.assertIn('risk_level', risk)
            self.assertIn('risk_factors', risk)
    
    def test_autonomous_configure_endpoint(self):
        """Test /api/farm/autonomous/configure endpoint"""
        with patch('enhanced_weather_api.autonomous_farm_twin') as mock_twin:
            # Mock decision engine and optimizer
            mock_decision_engine = MagicMock()
            mock_decision_engine.decision_thresholds = {
                'min_roi_percentage': 15,
                'max_risk_score': 0.4,
                'min_confidence': 0.7
            }
            mock_optimizer = MagicMock()
            mock_optimizer.operation_costs = {
                'irrigation': {'cost_per_ha': 15},
                'fertilizer_n': {'cost_per_ha': 120}
            }
            mock_twin.decision_engine = mock_decision_engine
            mock_twin.economic_optimizer = mock_optimizer
            
            # Test configuration update
            config_data = {
                'decision_thresholds': {
                    'min_roi_percentage': 20,
                    'max_risk_score': 0.3
                },
                'operation_costs': {
                    'irrigation': {'cost_per_ha': 18}
                }
            }
            
            response = self.app.post('/api/farm/autonomous/configure',
                                   data=json.dumps(config_data),
                                   content_type='application/json')
            
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # Check response structure
            self.assertIn('message', data)
            self.assertIn('current_config', data)
            
            # Check current config
            current_config = data['current_config']
            self.assertIn('decision_thresholds', current_config)
            self.assertIn('operation_costs', current_config)
    
    def test_stream_endpoint_options(self):
        """Test OPTIONS request for stream endpoint"""
        response = self.app.options('/api/farm/stream')
        
        self.assertEqual(response.status_code, 200)
        
        # Check CORS headers
        headers = response.headers
        self.assertIn('Access-Control-Allow-Origin', headers)
        self.assertIn('Access-Control-Allow-Methods', headers)
        self.assertIn('Access-Control-Allow-Headers', headers)
        self.assertIn('Access-Control-Allow-Credentials', headers)

class TestAPIErrorHandling(unittest.TestCase):
    """Test API error handling"""
    
    def setUp(self):
        """Set up test client"""
        self.app = app.test_client()
        self.app.testing = True
    
    def test_invalid_endpoint(self):
        """Test 404 for invalid endpoint"""
        response = self.app.get('/api/farm/invalid')
        self.assertEqual(response.status_code, 404)
    
    def test_method_not_allowed(self):
        """Test 405 for wrong HTTP method"""
        response = self.app.post('/api/farm/current')
        self.assertEqual(response.status_code, 405)
    
    def test_invalid_json_in_configure(self):
        """Test 400 for invalid JSON in configure endpoint"""
        response = self.app.post('/api/farm/autonomous/configure',
                               data='invalid json',
                               content_type='application/json')
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)
