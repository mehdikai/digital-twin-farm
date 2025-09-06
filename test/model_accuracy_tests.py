"""
Model Accuracy Validation Tests
Validates prediction accuracy and model performance
"""

import unittest
import sys
import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.model_selection import cross_val_score

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Import model validation functions (to be created)
from model_validator import (
    validate_spatial_model_accuracy, validate_economic_model_accuracy,
    validate_yield_prediction_accuracy, validate_autonomous_decision_accuracy,
    calculate_model_metrics, cross_validate_model
)

class TestSpatialModelAccuracy(unittest.TestCase):
    """Test spatial model accuracy validation"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Generate synthetic test data
        np.random.seed(42)
        self.n_samples = 100
        
        # Generate synthetic soil moisture data
        self.actual_moisture = np.random.uniform(0.1, 0.8, self.n_samples)
        self.predicted_moisture = self.actual_moisture + np.random.normal(0, 0.05, self.n_samples)
        
        # Generate synthetic temperature data
        self.actual_temperature = np.random.uniform(15, 35, self.n_samples)
        self.predicted_temperature = self.actual_temperature + np.random.normal(0, 2, self.n_samples)
        
        # Generate synthetic soil properties
        self.actual_ph = np.random.uniform(5.5, 8.5, self.n_samples)
        self.predicted_ph = self.actual_ph + np.random.normal(0, 0.3, self.n_samples)
    
    def test_moisture_prediction_accuracy(self):
        """Test soil moisture prediction accuracy"""
        # Calculate metrics
        mae = mean_absolute_error(self.actual_moisture, self.predicted_moisture)
        rmse = np.sqrt(mean_squared_error(self.actual_moisture, self.predicted_moisture))
        r2 = r2_score(self.actual_moisture, self.predicted_moisture)
        
        # Validate accuracy
        result = validate_spatial_model_accuracy(
            'moisture',
            self.actual_moisture,
            self.predicted_moisture
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('rmse', result['metrics'])
        self.assertIn('r2_score', result['metrics'])
        self.assertIn('accuracy_score', result['metrics'])
        
        # Check metric values match
        self.assertAlmostEqual(result['metrics']['mae'], mae, places=4)
        self.assertAlmostEqual(result['metrics']['rmse'], rmse, places=4)
        self.assertAlmostEqual(result['metrics']['r2_score'], r2, places=4)
        
        # Check accuracy thresholds
        self.assertGreater(result['metrics']['accuracy_score'], 0.7)  # Should be > 70%
        self.assertLess(result['metrics']['mae'], 0.1)  # Should be < 10% error
    
    def test_temperature_prediction_accuracy(self):
        """Test soil temperature prediction accuracy"""
        result = validate_spatial_model_accuracy(
            'temperature',
            self.actual_temperature,
            self.predicted_temperature
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('rmse', result['metrics'])
        self.assertIn('r2_score', result['metrics'])
        
        # Check temperature-specific thresholds
        self.assertLess(result['metrics']['mae'], 3.0)  # Should be < 3°C error
        self.assertGreater(result['metrics']['r2_score'], 0.5)  # Should be > 50% correlation
    
    def test_ph_prediction_accuracy(self):
        """Test soil pH prediction accuracy"""
        result = validate_spatial_model_accuracy(
            'ph',
            self.actual_ph,
            self.predicted_ph
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('rmse', result['metrics'])
        
        # Check pH-specific thresholds
        self.assertLess(result['metrics']['mae'], 0.5)  # Should be < 0.5 pH error
        self.assertGreater(result['metrics']['r2_score'], 0.6)  # Should be > 60% correlation
    
    def test_poor_accuracy_detection(self):
        """Test detection of poor model accuracy"""
        # Generate poor predictions
        poor_predictions = self.actual_moisture + np.random.normal(0, 0.3, self.n_samples)
        
        result = validate_spatial_model_accuracy(
            'moisture',
            self.actual_moisture,
            poor_predictions
        )
        
        self.assertFalse(result['valid'])
        self.assertIn('accuracy_warnings', result)
        self.assertLess(result['metrics']['r2_score'], 0.5)
    
    def test_spatial_consistency(self):
        """Test spatial consistency of predictions"""
        # Generate spatial grid data
        grid_size = 10
        actual_grid = np.random.uniform(0.1, 0.8, (grid_size, grid_size))
        predicted_grid = actual_grid + np.random.normal(0, 0.05, (grid_size, grid_size))
        
        result = validate_spatial_model_accuracy(
            'moisture',
            actual_grid.flatten(),
            predicted_grid.flatten(),
            spatial_consistency=True
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('spatial_consistency_score', result['metrics'])
        self.assertGreater(result['metrics']['spatial_consistency_score'], 0.7)

class TestEconomicModelAccuracy(unittest.TestCase):
    """Test economic model accuracy validation"""
    
    def setUp(self):
        """Set up test fixtures"""
        np.random.seed(42)
        self.n_samples = 50
        
        # Generate synthetic ROI data
        self.actual_roi = np.random.uniform(5, 50, self.n_samples)
        self.predicted_roi = self.actual_roi + np.random.normal(0, 5, self.n_samples)
        
        # Generate synthetic cost data
        self.actual_cost = np.random.uniform(10, 200, self.n_samples)
        self.predicted_cost = self.actual_cost + np.random.normal(0, 20, self.n_samples)
        
        # Generate synthetic benefit data
        self.actual_benefit = np.random.uniform(15, 300, self.n_samples)
        self.predicted_benefit = self.actual_benefit + np.random.normal(0, 30, self.n_samples)
    
    def test_roi_prediction_accuracy(self):
        """Test ROI prediction accuracy"""
        result = validate_economic_model_accuracy(
            'roi',
            self.actual_roi,
            self.predicted_roi
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('rmse', result['metrics'])
        self.assertIn('r2_score', result['metrics'])
        self.assertIn('percentage_error', result['metrics'])
        
        # Check ROI-specific thresholds
        self.assertLess(result['metrics']['percentage_error'], 20)  # Should be < 20% error
        self.assertGreater(result['metrics']['r2_score'], 0.6)  # Should be > 60% correlation
    
    def test_cost_prediction_accuracy(self):
        """Test cost prediction accuracy"""
        result = validate_economic_model_accuracy(
            'cost',
            self.actual_cost,
            self.predicted_cost
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('percentage_error', result['metrics'])
        
        # Check cost-specific thresholds
        self.assertLess(result['metrics']['percentage_error'], 25)  # Should be < 25% error
    
    def test_benefit_prediction_accuracy(self):
        """Test benefit prediction accuracy"""
        result = validate_economic_model_accuracy(
            'benefit',
            self.actual_benefit,
            self.predicted_benefit
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('percentage_error', result['metrics'])
        
        # Check benefit-specific thresholds
        self.assertLess(result['metrics']['percentage_error'], 30)  # Should be < 30% error
    
    def test_decision_accuracy(self):
        """Test autonomous decision accuracy"""
        # Generate synthetic decision data
        actual_decisions = np.random.choice([True, False], self.n_samples)
        predicted_decisions = actual_decisions.copy()
        # Add some errors
        error_indices = np.random.choice(self.n_samples, size=int(self.n_samples * 0.1), replace=False)
        predicted_decisions[error_indices] = ~predicted_decisions[error_indices]
        
        result = validate_economic_model_accuracy(
            'decisions',
            actual_decisions,
            predicted_decisions
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('accuracy', result['metrics'])
        self.assertIn('precision', result['metrics'])
        self.assertIn('recall', result['metrics'])
        self.assertIn('f1_score', result['metrics'])
        
        # Check decision-specific thresholds
        self.assertGreater(result['metrics']['accuracy'], 0.8)  # Should be > 80% accuracy
        self.assertGreater(result['metrics']['f1_score'], 0.7)  # Should be > 70% F1 score

class TestYieldPredictionAccuracy(unittest.TestCase):
    """Test yield prediction accuracy validation"""
    
    def setUp(self):
        """Set up test fixtures"""
        np.random.seed(42)
        self.n_samples = 30
        
        # Generate synthetic yield data
        self.actual_yield = np.random.uniform(2000, 5000, self.n_samples)
        self.predicted_yield = self.actual_yield + np.random.normal(0, 200, self.n_samples)
        
        # Generate synthetic crop stage data
        self.crop_stages = np.random.choice(['vegetative', 'flowering', 'fruit_development'], self.n_samples)
    
    def test_yield_prediction_accuracy(self):
        """Test yield prediction accuracy"""
        result = validate_yield_prediction_accuracy(
            self.actual_yield,
            self.predicted_yield
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('mae', result['metrics'])
        self.assertIn('rmse', result['metrics'])
        self.assertIn('r2_score', result['metrics'])
        self.assertIn('percentage_error', result['metrics'])
        self.assertIn('bias', result['metrics'])
        
        # Check yield-specific thresholds
        self.assertLess(result['metrics']['percentage_error'], 15)  # Should be < 15% error
        self.assertGreater(result['metrics']['r2_score'], 0.7)  # Should be > 70% correlation
        self.assertLess(abs(result['metrics']['bias']), 100)  # Should be < 100 kg/ha bias
    
    def test_stage_specific_accuracy(self):
        """Test accuracy by crop stage"""
        for stage in ['vegetative', 'flowering', 'fruit_development']:
            stage_mask = self.crop_stages == stage
            if np.sum(stage_mask) > 5:  # Only test if enough samples
                result = validate_yield_prediction_accuracy(
                    self.actual_yield[stage_mask],
                    self.predicted_yield[stage_mask],
                    crop_stage=stage
                )
                
                self.assertTrue(result['valid'])
                self.assertIn('stage_specific_accuracy', result['metrics'])
    
    def test_seasonal_accuracy_trends(self):
        """Test seasonal accuracy trends"""
        # Generate seasonal data
        seasons = np.random.choice(['spring', 'summer', 'fall'], self.n_samples)
        
        result = validate_yield_prediction_accuracy(
            self.actual_yield,
            self.predicted_yield,
            seasonal_analysis=True,
            seasons=seasons
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('seasonal_accuracy', result['metrics'])
        self.assertIn('best_season', result['metrics'])
        self.assertIn('worst_season', result['metrics'])

class TestAutonomousDecisionAccuracy(unittest.TestCase):
    """Test autonomous decision accuracy validation"""
    
    def setUp(self):
        """Set up test fixtures"""
        np.random.seed(42)
        self.n_samples = 100
        
        # Generate synthetic decision data
        self.actual_decisions = np.random.choice([True, False], self.n_samples)
        self.predicted_decisions = self.actual_decisions.copy()
        # Add some errors
        error_indices = np.random.choice(self.n_samples, size=int(self.n_samples * 0.15), replace=False)
        self.predicted_decisions[error_indices] = ~self.predicted_decisions[error_indices]
        
        # Generate synthetic confidence scores that correlate with accuracy
        # Higher confidence for correct predictions, lower for incorrect ones
        correct_predictions = (self.actual_decisions == self.predicted_decisions).astype(float)
        self.confidence_scores = 0.5 + 0.4 * correct_predictions + np.random.normal(0, 0.1, self.n_samples)
        self.confidence_scores = np.clip(self.confidence_scores, 0.1, 1.0)
        
        # Generate synthetic operation types
        self.operation_types = np.random.choice(['irrigation', 'fertilizer_n', 'pesticide_fungal'], self.n_samples)
    
    def test_decision_accuracy_overall(self):
        """Test overall decision accuracy"""
        result = validate_autonomous_decision_accuracy(
            self.actual_decisions,
            self.predicted_decisions,
            self.confidence_scores
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('accuracy', result['metrics'])
        self.assertIn('precision', result['metrics'])
        self.assertIn('recall', result['metrics'])
        self.assertIn('f1_score', result['metrics'])
        self.assertIn('confidence_correlation', result['metrics'])
        
        # Check decision-specific thresholds
        self.assertGreater(result['metrics']['accuracy'], 0.75)  # Should be > 75% accuracy
        self.assertGreater(result['metrics']['f1_score'], 0.6)  # Should be > 60% F1 score
    
    def test_operation_specific_accuracy(self):
        """Test accuracy by operation type"""
        for operation in ['irrigation', 'fertilizer_n', 'pesticide_fungal']:
            op_mask = self.operation_types == operation
            if np.sum(op_mask) > 10:  # Only test if enough samples
                result = validate_autonomous_decision_accuracy(
                    self.actual_decisions[op_mask],
                    self.predicted_decisions[op_mask],
                    self.confidence_scores[op_mask],
                    operation_type=operation
                )
                
                self.assertTrue(result['valid'])
                self.assertIn('operation_specific_accuracy', result['metrics'])
    
    def test_confidence_correlation(self):
        """Test correlation between confidence and accuracy"""
        result = validate_autonomous_decision_accuracy(
            self.actual_decisions,
            self.predicted_decisions,
            self.confidence_scores
        )
        
        self.assertIn('confidence_correlation', result['metrics'])
        self.assertGreater(result['metrics']['confidence_correlation'], 0.3)  # Should be > 30% correlation
    
    def test_risk_assessment_accuracy(self):
        """Test risk assessment accuracy"""
        # Generate synthetic risk scores
        risk_scores = np.random.uniform(0, 1, self.n_samples)
        
        result = validate_autonomous_decision_accuracy(
            self.actual_decisions,
            self.predicted_decisions,
            self.confidence_scores,
            risk_scores=risk_scores
        )
        
        self.assertTrue(result['valid'])
        self.assertIn('risk_assessment_accuracy', result['metrics'])
        self.assertIn('high_risk_accuracy', result['metrics'])
        self.assertIn('low_risk_accuracy', result['metrics'])

# Create a proper scikit-learn compatible mock model
class MockModel(BaseEstimator, RegressorMixin):
    """Mock model that's compatible with scikit-learn"""
    
    def __init__(self, noise_level=0.1):
        self.noise_level = noise_level
        self.is_fitted_ = False
    
    def fit(self, X, y):
        """Fit the model (just store the data)"""
        self.X_train_ = X
        self.y_train_ = y
        self.is_fitted_ = True
        return self
    
    def predict(self, X):
        """Make predictions with some noise"""
        if not hasattr(self, 'is_fitted_') or not self.is_fitted_:
            # For the test, we'll return noisy predictions based on the mean
            return np.random.normal(0, 1, len(X))
        
        # Simple prediction: add noise to the mean of training data
        y_mean = np.mean(self.y_train_) if hasattr(self, 'y_train_') else 0
        return np.full(len(X), y_mean) + np.random.normal(0, self.noise_level, len(X))

class TestModelMetricsCalculation(unittest.TestCase):
    """Test model metrics calculation utilities"""
    
    def test_calculate_model_metrics(self):
        """Test general model metrics calculation"""
        actual = np.array([1, 2, 3, 4, 5])
        predicted = np.array([1.1, 1.9, 3.2, 3.8, 5.1])
        
        metrics = calculate_model_metrics(actual, predicted)
        
        self.assertIn('mae', metrics)
        self.assertIn('rmse', metrics)
        self.assertIn('r2_score', metrics)
        self.assertIn('percentage_error', metrics)
        
        # Check calculations
        expected_mae = np.mean(np.abs(actual - predicted))
        self.assertAlmostEqual(metrics['mae'], expected_mae, places=4)
    
    def test_cross_validate_model(self):
        """Test cross-validation functionality"""
        # Generate synthetic data
        np.random.seed(42)
        X = np.random.randn(100, 5)
        y = np.random.randn(100)
        
        # Use proper scikit-learn compatible model
        mock_model = MockModel(noise_level=0.1)
        
        cv_results = cross_validate_model(mock_model, X, y, cv=5)
        
        self.assertIn('cv_scores', cv_results)
        self.assertIn('mean_score', cv_results)
        self.assertIn('std_score', cv_results)
        
        # The model should return valid cross-validation results
        self.assertTrue(cv_results['valid'])
        self.assertEqual(len(cv_results['cv_scores']), 5)
        self.assertIsInstance(cv_results['mean_score'], (int, float))
        self.assertIsInstance(cv_results['std_score'], (int, float))
    
    def test_cross_validate_model_with_custom_scoring(self):
        """Test cross-validation with custom scoring"""
        np.random.seed(42)
        X = np.random.randn(50, 3)
        y = np.random.randn(50)
        
        mock_model = MockModel(noise_level=0.05)
        
        # Test with different scoring methods
        for scoring in ['neg_mean_absolute_error', 'neg_mean_squared_error', 'r2']:
            cv_results = cross_validate_model(mock_model, X, y, cv=3, scoring=scoring)
            
            self.assertIn('cv_scores', cv_results)
            self.assertIn('mean_score', cv_results)
            self.assertIn('std_score', cv_results)
            self.assertTrue(cv_results['valid'])

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)