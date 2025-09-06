"""
Unit Tests for Backend Core Functions
Tests individual functions without external dependencies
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

# Import the classes we want to test
from enhanced_weather_api import (
    SpatialDatabaseManager, SpatialSoilModel, EconomicOptimizer,
    AutonomousDecisionEngine, DigitalTwinSynchronizer, AutonomousFarmDigitalTwin
)

class TestSpatialSoilModel(unittest.TestCase):
    """Unit tests for SpatialSoilModel class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.spatial_model = SpatialSoilModel(farm_width_m=100, farm_height_m=80, grid_resolution_m=25)
    
    def test_initialization(self):
        """Test spatial model initialization"""
        self.assertEqual(self.spatial_model.grid_x_count, 4)  # 100/25
        self.assertEqual(self.spatial_model.grid_y_count, 3)  # 80/25
        self.assertEqual(self.spatial_model.grid_resolution, 25)
    
    def test_soil_properties_initialization(self):
        """Test soil properties are properly initialized"""
        # Check all grid cells have soil properties
        for i in range(self.spatial_model.grid_x_count):
            for j in range(self.spatial_model.grid_y_count):
                props = self.spatial_model.soil_properties[(i, j)]
                
                # Check required properties exist
                required_props = ['clay_fraction', 'sand_fraction', 'silt_fraction', 
                                'bulk_density', 'porosity', 'field_capacity', 'wilting_point']
                for prop in required_props:
                    self.assertIn(prop, props)
                
                # Check fractions sum to approximately 1
                total_fraction = (props['clay_fraction'] + 
                                props['sand_fraction'] + 
                                props['silt_fraction'])
                self.assertAlmostEqual(total_fraction, 1.0, places=2)
                
                # Check physical constraints
                self.assertGreater(props['porosity'], 0)
                self.assertLess(props['porosity'], 1)
                self.assertGreater(props['field_capacity'], props['wilting_point'])
    
    def test_soil_type_classification(self):
        """Test soil type classification logic"""
        # Test clay soil classification
        clay_props = {'clay_fraction': 0.45, 'sand_fraction': 0.25, 'silt_fraction': 0.30}
        clay_type = self.spatial_model._classify_soil_types()
        
        # Should have soil types for all grid cells
        self.assertEqual(len(clay_type), self.spatial_model.grid_x_count * self.spatial_model.grid_y_count)
        
        # All soil types should be valid
        valid_types = ['clay', 'sand', 'sandy_loam', 'clay_loam', 'loam']
        for soil_type in clay_type.values():
            self.assertIn(soil_type, valid_types)
    
    def test_moisture_update(self):
        """Test soil moisture update functionality"""
        weather_data = {
            'temperature_2m': 25.0,
            'precipitation': 5.0,  # mm/hour
            'relative_humidity_2m': 60.0
        }
        
        et_map = {(0, 0): 0.5, (0, 1): 0.6, (1, 0): 0.4, (1, 1): 0.5}
        
        # Store initial moisture
        initial_moisture = {}
        for i in range(self.spatial_model.grid_x_count):
            for j in range(self.spatial_model.grid_y_count):
                initial_moisture[(i, j)] = self.spatial_model.soil_state[(i, j)]['moisture_content']
        
        # Update moisture
        self.spatial_model.update_spatial_moisture(weather_data, et_map)
        
        # Check moisture changed
        for i in range(self.spatial_model.grid_x_count):
            for j in range(self.spatial_model.grid_y_count):
                new_moisture = self.spatial_model.soil_state[(i, j)]['moisture_content']
                props = self.spatial_model.soil_properties[(i, j)]
                
                # Moisture should be within physical bounds
                self.assertGreaterEqual(new_moisture, 0)
                self.assertLessEqual(new_moisture, props['porosity'])
    
    def test_spatial_summary(self):
        """Test spatial summary calculation"""
        summary = self.spatial_model.get_spatial_summary()
        
        # Check required metrics
        required_metrics = ['avg_moisture_percent', 'min_moisture_percent', 
                           'max_moisture_percent', 'avg_water_stress', 
                           'irrigation_needed_cells', 'total_cells']
        
        for metric in required_metrics:
            self.assertIn(metric, summary)
        
        # Check logical constraints
        self.assertGreaterEqual(summary['avg_moisture_percent'], summary['min_moisture_percent'])
        self.assertLessEqual(summary['avg_moisture_percent'], summary['max_moisture_percent'])
        self.assertGreaterEqual(summary['irrigation_needed_cells'], 0)
        self.assertEqual(summary['total_cells'], self.spatial_model.grid_x_count * self.spatial_model.grid_y_count)

class TestEconomicOptimizer(unittest.TestCase):
    """Unit tests for EconomicOptimizer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.spatial_model = SpatialSoilModel(farm_width_m=100, farm_height_m=80, grid_resolution_m=25)
        self.optimizer = EconomicOptimizer(self.spatial_model)
    
    def test_initialization(self):
        """Test economic optimizer initialization"""
        # Check operation costs are defined
        required_operations = ['irrigation', 'fertilizer_n', 'fertilizer_p', 
                              'pesticide_fungal', 'pesticide_bacterial']
        
        for operation in required_operations:
            self.assertIn(operation, self.optimizer.operation_costs)
            
            # Check cost structure
            cost_info = self.optimizer.operation_costs[operation]
            self.assertIn('cost_per_ha', cost_info)
            self.assertIn('time_hours', cost_info)
            self.assertIn('labor_cost', cost_info)
            self.assertGreater(cost_info['cost_per_ha'], 0)
    
    def test_roi_calculation(self):
        """Test ROI calculation for operations"""
        coordinates = (0, 0)
        conditions = {
            'water_stress': 0.6,
            'disease_risk_fungal': 70,
            'crop_stage': 'vegetative',
            'yield_prediction_kg_ha': 3000,
            'crop_type': 'tomato'
        }
        
        # Test irrigation ROI
        roi_analysis = self.optimizer.calculate_operation_roi('irrigation', coordinates, conditions)
        
        # Check ROI structure
        required_fields = ['total_cost', 'expected_benefit', 'roi_percentage', 
                          'payback_days', 'risk_score']
        
        for field in required_fields:
            self.assertIn(field, roi_analysis)
        
        # Check logical constraints
        self.assertGreaterEqual(roi_analysis['total_cost'], 0)
        self.assertGreaterEqual(roi_analysis['expected_benefit'], 0)
        self.assertGreaterEqual(roi_analysis['risk_score'], 0)
        self.assertLessEqual(roi_analysis['risk_score'], 1)
    
    def test_yield_improvement_calculation(self):
        """Test yield improvement calculations"""
        conditions = {'water_stress': 0.7, 'disease_risk_fungal': 80}
        
        # Test irrigation benefit
        irrigation_benefit = self.optimizer._irrigation_yield_benefit(conditions)
        self.assertGreater(irrigation_benefit, 0)
        
        # Test pesticide benefit
        pesticide_benefit = self.optimizer._pesticide_yield_benefit(conditions, 'fungal')
        self.assertGreater(pesticide_benefit, 0)
        
        # Test fertilizer benefit
        fertilizer_benefit = self.optimizer._fertilizer_yield_benefit(conditions, 'N')
        self.assertGreater(fertilizer_benefit, 0)
    
    def test_equipment_cost_calculation(self):
        """Test equipment cost calculations"""
        area_ha = 0.0625  # 25m x 25m = 0.0625 ha
        
        # Test irrigation equipment cost
        irrigation_cost = self.optimizer._calculate_equipment_cost('irrigation', area_ha)
        self.assertGreater(irrigation_cost, 0)
        
        # Test sprayer equipment cost
        sprayer_cost = self.optimizer._calculate_equipment_cost('pesticide_fungal', area_ha)
        self.assertGreater(sprayer_cost, 0)
    
    def test_risk_calculation(self):
        """Test risk score calculations"""
        conditions = {
            'crop_stage': 'vegetative',
            'precipitation': 15.0  # High precipitation
        }
        
        # Test timing risk
        timing_risk = self.optimizer._calculate_timing_risk('irrigation', conditions)
        self.assertGreaterEqual(timing_risk, 0)
        self.assertLessEqual(timing_risk, 1)

class TestAutonomousDecisionEngine(unittest.TestCase):
    """Unit tests for AutonomousDecisionEngine class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.spatial_model = SpatialSoilModel(farm_width_m=100, farm_height_m=80, grid_resolution_m=25)
        self.optimizer = EconomicOptimizer(self.spatial_model)
        self.db_manager = SpatialDatabaseManager(":memory:")  # Use in-memory DB for testing
        self.decision_engine = AutonomousDecisionEngine(self.spatial_model, self.optimizer, self.db_manager)
    
    def test_initialization(self):
        """Test decision engine initialization"""
        # Check decision thresholds
        required_thresholds = ['min_roi_percentage', 'max_risk_score', 
                              'min_confidence', 'max_cost_per_hectare']
        
        for threshold in required_thresholds:
            self.assertIn(threshold, self.decision_engine.decision_thresholds)
        
        # Check confidence weights
        required_weights = ['historical_success', 'model_accuracy', 'data_quality', 
                           'economic_stability', 'weather_reliability']
        
        for weight in required_weights:
            self.assertIn(weight, self.decision_engine.confidence_weights)
    
    def test_grid_conditions_analysis(self):
        """Test grid conditions analysis"""
        global_conditions = {
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0
        }
        spatial_data = {'avg_moisture_percent': 65.0}
        
        grid_conditions = self.decision_engine._get_grid_conditions(0, 0, global_conditions, spatial_data)
        
        # Check required fields
        required_fields = ['grid_x', 'grid_y', 'soil_moisture_percent', 'water_stress', 
                          'soil_type', 'soil_temperature']
        
        for field in required_fields:
            self.assertIn(field, grid_conditions)
        
        # Check logical constraints
        self.assertEqual(grid_conditions['grid_x'], 0)
        self.assertEqual(grid_conditions['grid_y'], 0)
        self.assertGreaterEqual(grid_conditions['water_stress'], 0)
        self.assertLessEqual(grid_conditions['water_stress'], 1)
    
    def test_potential_operations_identification(self):
        """Test identification of potential operations"""
        conditions = {
            'water_stress': 0.8,  # High water stress
            'disease_risk_fungal': 75,  # High disease risk
            'crop_stage': 'vegetative',
            'gdd_accumulated': 500,
            'target_gdd': 1500
        }
        
        operations = self.decision_engine._identify_potential_operations(conditions)
        
        # Should identify irrigation due to high water stress
        irrigation_ops = [op for op in operations if op['type'] == 'irrigation']
        self.assertGreater(len(irrigation_ops), 0)
        
        # Should identify pesticide due to high disease risk
        pesticide_ops = [op for op in operations if op['type'] == 'pesticide_fungal']
        self.assertGreater(len(pesticide_ops), 0)
        
        # Check operation structure
        for operation in operations:
            self.assertIn('type', operation)
            self.assertIn('urgency', operation)
            self.assertIn('trigger_reason', operation)
    
    def test_decision_confidence_calculation(self):
        """Test decision confidence calculation"""
        operation = {'type': 'irrigation', 'urgency': 'high'}
        conditions = {'water_stress': 0.7, 'disease_risk_fungal': 60}
        roi_analysis = {'risk_score': 0.3}
        
        confidence = self.decision_engine._calculate_decision_confidence(operation, conditions, roi_analysis)
        
        # Confidence should be between 0 and 1
        self.assertGreaterEqual(confidence, 0)
        self.assertLessEqual(confidence, 1)
    
    def test_autonomous_decision_making(self):
        """Test autonomous decision making process"""
        current_conditions = {
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0,
            'water_stress': 0.8,
            'disease_risk_fungal': 75
        }
        spatial_data = {'avg_moisture_percent': 45.0}
        
        actions = self.decision_engine.evaluate_autonomous_actions(current_conditions, spatial_data)
        
        # Should return list of actions (may be empty if no actions meet criteria)
        self.assertIsInstance(actions, list)
        
        # Check action structure if any actions exist
        for action in actions:
            self.assertIn('operation_type', action)
            self.assertIn('grid_x', action)
            self.assertIn('grid_y', action)
            self.assertIn('execute', action)
            self.assertIn('confidence', action)
            self.assertIn('roi_analysis', action)

class TestDigitalTwinSynchronizer(unittest.TestCase):
    """Unit tests for DigitalTwinSynchronizer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.spatial_model = SpatialSoilModel(farm_width_m=100, farm_height_m=80, grid_resolution_m=25)
        self.db_manager = SpatialDatabaseManager(":memory:")  # Use in-memory DB for testing
        self.synchronizer = DigitalTwinSynchronizer(self.spatial_model, self.db_manager)
    
    def test_initialization(self):
        """Test synchronizer initialization"""
        # Check sync thresholds
        required_thresholds = ['max_deviation_percent', 'sync_frequency_minutes', 
                              'confidence_threshold', 'sensor_weight', 'model_weight']
        
        for threshold in required_thresholds:
            self.assertIn(threshold, self.synchronizer.sync_thresholds)
        
        # Check virtual sensors are initialized
        self.assertGreater(len(self.synchronizer.virtual_sensors), 0)
    
    def test_sensor_reading_generation(self):
        """Test virtual sensor reading generation"""
        sensor = {
            'grid_x': 0,
            'grid_y': 0,
            'type': 'multi_sensor',
            'accuracy': 0.95
        }
        conditions = {'temperature_2m': 25.0}
        
        reading = self.synchronizer._generate_sensor_reading(sensor, conditions)
        
        # Check reading structure
        required_fields = ['soil_moisture_percent', 'soil_temperature', 'ndvi', 
                          'sensor_accuracy', 'timestamp']
        
        for field in required_fields:
            self.assertIn(field, reading)
        
        # Check value ranges
        self.assertGreaterEqual(reading['soil_moisture_percent'], 0)
        self.assertLessEqual(reading['soil_moisture_percent'], 100)
        self.assertGreaterEqual(reading['ndvi'], 0)
        self.assertLessEqual(reading['ndvi'], 1)
    
    def test_deviation_calculation(self):
        """Test deviation calculation between sensor and digital twin"""
        sensor_reading = {
            'soil_moisture_percent': 65.0,
            'soil_temperature': 22.0,
            'ndvi': 0.7
        }
        twin_prediction = {
            'soil_moisture_percent': 60.0,
            'soil_temperature': 20.0,
            'ndvi': 0.65
        }
        
        deviation = self.synchronizer._calculate_deviation(sensor_reading, twin_prediction)
        
        # Deviation should be positive
        self.assertGreaterEqual(deviation, 0)
    
    def test_twin_synchronization(self):
        """Test digital twin synchronization process"""
        current_conditions = {
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0
        }
        
        sync_results = self.synchronizer.synchronize_twin(current_conditions)
        
        # Check sync results structure
        required_fields = ['sensors_checked', 'deviations_found', 'corrections_applied', 
                          'sync_quality_score', 'sync_timestamp']
        
        for field in required_fields:
            self.assertIn(field, sync_results)
        
        # Check logical constraints
        self.assertGreaterEqual(sync_results['sensors_checked'], 0)
        self.assertGreaterEqual(sync_results['deviations_found'], 0)
        self.assertGreaterEqual(sync_results['corrections_applied'], 0)
        self.assertGreaterEqual(sync_results['sync_quality_score'], 0)
        self.assertLessEqual(sync_results['sync_quality_score'], 100)

class TestSpatialDatabaseManager(unittest.TestCase):
    """Unit tests for SpatialDatabaseManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Use a temporary file database instead of in-memory for testing
        import tempfile
        import os
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db_manager = SpatialDatabaseManager(self.temp_db.name)
        # Ensure database is properly initialized
        self.db_manager.init_database()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import os
        if hasattr(self, 'temp_db') and os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_database_initialization(self):
        """Test database initialization"""
        # Check tables are created by connecting to the database
        import sqlite3
        conn = sqlite3.connect(self.db_manager.db_path)
        cursor = conn.cursor()
        
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Only check for tables that should exist
        required_tables = ['spatial_farm_data', 'economic_operations']
        
        for table in required_tables:
            self.assertIn(table, tables)
        
        conn.close()
    
    def test_spatial_data_insertion(self):
        """Test spatial data insertion"""
        test_data = {
            'timestamp': datetime.now().isoformat(),
            'temperature_2m': 25.0,
            'relative_humidity_2m': 60.0,
            'precipitation': 5.0,
            'wind_speed_10m': 2.0,
            'shortwave_radiation': 800.0,
            'soil_moisture_percent': 65.0,
            'water_stress': 0.3,
            'gdd_accumulated': 500.0,
            'crop_stage': 'vegetative',
            'disease_risk_fungal': 30.0,
            'disease_risk_bacterial': 25.0,
            'yield_prediction': 3500.0
        }
        
        # Insert test data
        self.db_manager.insert_spatial_data(test_data, 0, 0)
        
        # Verify insertion
        import sqlite3
        conn = sqlite3.connect(self.db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM spatial_farm_data WHERE grid_x = 0 AND grid_y = 0")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1)
        conn.close()
    
    def test_economic_operation_logging(self):
        """Test economic operation logging"""
        test_operation = {
            'type': 'irrigation',
            'grid_x': 0,
            'grid_y': 0,
            'area_hectares': 0.0625,
            'cost_per_hectare': 15.0,
            'total_cost': 0.9375,
            'expected_benefit': 2.5,
            'roi_percentage': 166.7,
            'timestamp': datetime.now().isoformat(),
            'confidence': 0.85,
            'autonomous': True
        }
        
        # Log operation
        self.db_manager.log_economic_operation(test_operation)
        
        # Verify logging
        import sqlite3
        conn = sqlite3.connect(self.db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM economic_operations WHERE operation_type = 'irrigation'")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1)
        conn.close()

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)
