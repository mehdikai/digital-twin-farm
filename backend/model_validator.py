"""
Model Validation Module
Provides comprehensive model validation and accuracy testing
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.model_selection import cross_val_score
import json

class ModelValidator:
    """Comprehensive model validation and accuracy testing"""
    
    def __init__(self):
        self.validation_metrics = {}
        self.model_performance = {}
    
    def validate_prediction_model(self, y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "model") -> Dict[str, Any]:
        """Validate a prediction model's performance"""
        validation_result = {
            'model_name': model_name,
            'valid': True,
            'metrics': {},
            'errors': [],
            'warnings': []
        }
        
        try:
            # Basic validation
            if len(y_true) != len(y_pred):
                validation_result['errors'].append("True and predicted arrays have different lengths")
                validation_result['valid'] = False
                return validation_result
            
            if len(y_true) == 0:
                validation_result['errors'].append("Empty prediction arrays")
                validation_result['valid'] = False
                return validation_result
            
            # Calculate metrics
            mse = mean_squared_error(y_true, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_true, y_pred)
            r2 = r2_score(y_true, y_pred)
            
            # Calculate additional metrics
            mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100 if np.any(y_true != 0) else float('inf')
            max_error = np.max(np.abs(y_true - y_pred))
            mean_error = np.mean(y_true - y_pred)
            
            # Calculate percentage error
            percentage_error = np.mean(np.abs((y_true - y_pred) / y_true)) * 100 if np.any(y_true != 0) else float('inf')
            
            validation_result['metrics'] = {
                'mse': float(mse),
                'rmse': float(rmse),
                'mae': float(mae),
                'r2_score': float(r2),
                'mape': float(mape),
                'percentage_error': float(percentage_error),
                'max_error': float(max_error),
                'mean_error': float(mean_error),
                'sample_size': len(y_true)
            }
            
            # Performance thresholds
            if r2 < 0.5:
                validation_result['warnings'].append(f"Low R² score: {r2:.3f}")
            if mape > 20:
                validation_result['warnings'].append(f"High MAPE: {mape:.1f}%")
            if rmse > np.std(y_true) * 2:
                validation_result['warnings'].append(f"High RMSE relative to data variance")
            
            # Overall performance rating
            if r2 >= 0.9 and mape <= 10:
                validation_result['performance_rating'] = 'excellent'
            elif r2 >= 0.8 and mape <= 15:
                validation_result['performance_rating'] = 'good'
            elif r2 >= 0.6 and mape <= 25:
                validation_result['performance_rating'] = 'fair'
            else:
                validation_result['performance_rating'] = 'poor'
                validation_result['warnings'].append("Model performance below acceptable thresholds")
            
            # Add accuracy warnings for poor performance
            if r2 < 0.5 or mape > 20:
                validation_result['accuracy_warnings'] = validation_result['warnings']
            
            # Mark as invalid for very poor performance
            if r2 < 0.3 or mape > 50:
                validation_result['valid'] = False
            
        except Exception as e:
            validation_result['errors'].append(f"Error calculating metrics: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def validate_classification_model(self, y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "classifier") -> Dict[str, Any]:
        """Validate a classification model's performance"""
        validation_result = {
            'model_name': model_name,
            'valid': True,
            'metrics': {},
            'errors': [],
            'warnings': []
        }
        
        try:
            # Basic validation
            if len(y_true) != len(y_pred):
                validation_result['errors'].append("True and predicted arrays have different lengths")
                validation_result['valid'] = False
                return validation_result
            
            if len(y_true) == 0:
                validation_result['errors'].append("Empty prediction arrays")
                validation_result['valid'] = False
                return validation_result
            
            # Calculate classification metrics
            from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
            
            accuracy = accuracy_score(y_true, y_pred)
            precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
            recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
            f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
            
            # Confusion matrix
            cm = confusion_matrix(y_true, y_pred)
            
            validation_result['metrics'] = {
                'accuracy': float(accuracy),
                'precision': float(precision),
                'recall': float(recall),
                'f1_score': float(f1),
                'confusion_matrix': cm.tolist(),
                'sample_size': len(y_true)
            }
            
            # Performance thresholds
            if accuracy < 0.7:
                validation_result['warnings'].append(f"Low accuracy: {accuracy:.3f}")
            if f1 < 0.6:
                validation_result['warnings'].append(f"Low F1 score: {f1:.3f}")
            
            # Overall performance rating
            if accuracy >= 0.95 and f1 >= 0.9:
                validation_result['performance_rating'] = 'excellent'
            elif accuracy >= 0.85 and f1 >= 0.8:
                validation_result['performance_rating'] = 'good'
            elif accuracy >= 0.75 and f1 >= 0.7:
                validation_result['performance_rating'] = 'fair'
            else:
                validation_result['performance_rating'] = 'poor'
                validation_result['warnings'].append("Model performance below acceptable thresholds")
            
        except Exception as e:
            validation_result['errors'].append(f"Error calculating metrics: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def validate_time_series_model(self, y_true: np.ndarray, y_pred: np.ndarray, timestamps: List[datetime], model_name: str = "time_series") -> Dict[str, Any]:
        """Validate a time series model's performance"""
        validation_result = {
            'model_name': model_name,
            'valid': True,
            'metrics': {},
            'errors': [],
            'warnings': []
        }
        
        try:
            # Basic validation
            if len(y_true) != len(y_pred) or len(y_true) != len(timestamps):
                validation_result['errors'].append("Arrays and timestamps have different lengths")
                validation_result['valid'] = False
                return validation_result
            
            if len(y_true) == 0:
                validation_result['errors'].append("Empty prediction arrays")
                validation_result['valid'] = False
                return validation_result
            
            # Calculate time series specific metrics
            mse = mean_squared_error(y_true, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_true, y_pred)
            mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100 if np.any(y_true != 0) else float('inf')
            
            # Calculate directional accuracy (for trend prediction)
            if len(y_true) > 1:
                true_direction = np.diff(y_true) > 0
                pred_direction = np.diff(y_pred) > 0
                directional_accuracy = np.mean(true_direction == pred_direction)
            else:
                directional_accuracy = 0.0
            
            # Calculate lag-1 autocorrelation of residuals
            residuals = y_true - y_pred
            if len(residuals) > 1:
                lag1_autocorr = np.corrcoef(residuals[:-1], residuals[1:])[0, 1] if len(residuals) > 1 else 0
            else:
                lag1_autocorr = 0
            
            validation_result['metrics'] = {
                'mse': float(mse),
                'rmse': float(rmse),
                'mae': float(mae),
                'mape': float(mape),
                'directional_accuracy': float(directional_accuracy),
                'lag1_autocorr_residuals': float(lag1_autocorr),
                'sample_size': len(y_true)
            }
            
            # Time series specific warnings
            if directional_accuracy < 0.6:
                validation_result['warnings'].append(f"Low directional accuracy: {directional_accuracy:.3f}")
            if abs(lag1_autocorr) > 0.3:
                validation_result['warnings'].append(f"High residual autocorrelation: {lag1_autocorr:.3f}")
            
            # Overall performance rating
            if mape <= 10 and directional_accuracy >= 0.8:
                validation_result['performance_rating'] = 'excellent'
            elif mape <= 15 and directional_accuracy >= 0.7:
                validation_result['performance_rating'] = 'good'
            elif mape <= 25 and directional_accuracy >= 0.6:
                validation_result['performance_rating'] = 'fair'
            else:
                validation_result['performance_rating'] = 'poor'
                validation_result['warnings'].append("Time series model performance below acceptable thresholds")
            
        except Exception as e:
            validation_result['errors'].append(f"Error calculating metrics: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def cross_validate_model(self, model, X: np.ndarray, y: np.ndarray, cv_folds: int = 5) -> Dict[str, Any]:
        """Perform cross-validation on a model"""
        validation_result = {
            'valid': True,
            'cv_scores': [],
            'mean_cv_score': 0.0,
            'mean_score': 0.0,  # Alias for mean_cv_score
            'std_cv_score': 0.0,
            'std_score': 0.0,  # Alias for std_cv_score
            'errors': []
        }
        
        try:
            # Perform cross-validation
            cv_scores = cross_val_score(model, X, y, cv=cv_folds, scoring='r2')
            
            validation_result['cv_scores'] = cv_scores.tolist()
            validation_result['mean_cv_score'] = float(np.mean(cv_scores))
            validation_result['mean_score'] = float(np.mean(cv_scores))  # Alias
            validation_result['std_cv_score'] = float(np.std(cv_scores))
            validation_result['std_score'] = float(np.std(cv_scores))  # Alias
            
            # Check for overfitting
            if validation_result['std_cv_score'] > 0.2:
                validation_result['warnings'] = ["High variance in cross-validation scores - possible overfitting"]
            
        except Exception as e:
            validation_result['errors'].append(f"Error in cross-validation: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def validate_model_stability(self, model_performances: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate model stability across multiple runs"""
        validation_result = {
            'valid': True,
            'stability_metrics': {},
            'errors': [],
            'warnings': []
        }
        
        try:
            if len(model_performances) < 2:
                validation_result['errors'].append("Need at least 2 model performance records for stability analysis")
                validation_result['valid'] = False
                return validation_result
            
            # Extract metrics
            r2_scores = [perf.get('r2_score', 0) for perf in model_performances]
            mape_scores = [perf.get('mape', 100) for perf in model_performances]
            
            # Calculate stability metrics
            r2_std = np.std(r2_scores)
            mape_std = np.std(mape_scores)
            r2_cv = r2_std / np.mean(r2_scores) if np.mean(r2_scores) != 0 else float('inf')
            mape_cv = mape_std / np.mean(mape_scores) if np.mean(mape_scores) != 0 else float('inf')
            
            validation_result['stability_metrics'] = {
                'r2_mean': float(np.mean(r2_scores)),
                'r2_std': float(r2_std),
                'r2_cv': float(r2_cv),
                'mape_mean': float(np.mean(mape_scores)),
                'mape_std': float(mape_std),
                'mape_cv': float(mape_cv),
                'num_runs': len(model_performances)
            }
            
            # Stability warnings
            if r2_cv > 0.2:
                validation_result['warnings'].append(f"High R² coefficient of variation: {r2_cv:.3f}")
            if mape_cv > 0.3:
                validation_result['warnings'].append(f"High MAPE coefficient of variation: {mape_cv:.3f}")
            
            # Overall stability rating
            if r2_cv <= 0.1 and mape_cv <= 0.15:
                validation_result['stability_rating'] = 'excellent'
            elif r2_cv <= 0.15 and mape_cv <= 0.25:
                validation_result['stability_rating'] = 'good'
            elif r2_cv <= 0.25 and mape_cv <= 0.4:
                validation_result['stability_rating'] = 'fair'
            else:
                validation_result['stability_rating'] = 'poor'
                validation_result['warnings'].append("Model stability below acceptable thresholds")
            
        except Exception as e:
            validation_result['errors'].append(f"Error in stability analysis: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def validate_prediction_accuracy(self, predictions: List[Dict[str, Any]], actuals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate prediction accuracy for multiple predictions"""
        validation_result = {
            'valid': True,
            'overall_accuracy': 0.0,
            'field_accuracies': {},
            'errors': [],
            'warnings': []
        }
        
        try:
            if len(predictions) != len(actuals):
                validation_result['errors'].append("Predictions and actuals have different lengths")
                validation_result['valid'] = False
                return validation_result
            
            # Get all fields
            all_fields = set()
            for pred in predictions:
                all_fields.update(pred.keys())
            for actual in actuals:
                all_fields.update(actual.keys())
            
            field_accuracies = {}
            total_accuracy = 0
            valid_fields = 0
            
            for field in all_fields:
                pred_values = [pred.get(field) for pred in predictions if field in pred]
                actual_values = [actual.get(field) for actual in actuals if field in actual]
                
                if len(pred_values) == len(actual_values) and len(pred_values) > 0:
                    # Calculate accuracy for this field
                    if all(isinstance(v, (int, float)) for v in pred_values + actual_values):
                        # Numeric field
                        mse = mean_squared_error(actual_values, pred_values)
                        field_accuracy = max(0, 1 - mse / np.var(actual_values)) if np.var(actual_values) > 0 else 0
                    else:
                        # Categorical field
                        matches = sum(1 for p, a in zip(pred_values, actual_values) if p == a)
                        field_accuracy = matches / len(pred_values)
                    
                    field_accuracies[field] = float(field_accuracy)
                    total_accuracy += field_accuracy
                    valid_fields += 1
            
            validation_result['field_accuracies'] = field_accuracies
            validation_result['overall_accuracy'] = float(total_accuracy / valid_fields) if valid_fields > 0 else 0.0
            
            # Overall accuracy rating
            if validation_result['overall_accuracy'] >= 0.9:
                validation_result['accuracy_rating'] = 'excellent'
            elif validation_result['overall_accuracy'] >= 0.8:
                validation_result['accuracy_rating'] = 'good'
            elif validation_result['overall_accuracy'] >= 0.7:
                validation_result['accuracy_rating'] = 'fair'
            else:
                validation_result['accuracy_rating'] = 'poor'
                validation_result['warnings'].append("Overall prediction accuracy below acceptable thresholds")
            
        except Exception as e:
            validation_result['errors'].append(f"Error in accuracy validation: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result

# Convenience functions for backward compatibility
def validate_prediction_model(y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "model") -> Dict[str, Any]:
    """Validate a prediction model's performance"""
    validator = ModelValidator()
    return validator.validate_prediction_model(y_true, y_pred, model_name)

def validate_classification_model(y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "classifier") -> Dict[str, Any]:
    """Validate a classification model's performance"""
    validator = ModelValidator()
    return validator.validate_classification_model(y_true, y_pred, model_name)

def validate_time_series_model(y_true: np.ndarray, y_pred: np.ndarray, timestamps: List[datetime], model_name: str = "time_series") -> Dict[str, Any]:
    """Validate a time series model's performance"""
    validator = ModelValidator()
    return validator.validate_time_series_model(y_true, y_pred, timestamps, model_name)

def cross_validate_model(model, X: np.ndarray, y: np.ndarray, cv_folds: int = 5) -> Dict[str, Any]:
    """Perform cross-validation on a model"""
    validator = ModelValidator()
    return validator.cross_validate_model(model, X, y, cv_folds)

def validate_model_stability(model_performances: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate model stability across multiple runs"""
    validator = ModelValidator()
    return validator.validate_model_stability(model_performances)

def validate_prediction_accuracy(predictions: List[Dict[str, Any]], actuals: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Validate prediction accuracy for multiple predictions"""
    validator = ModelValidator()
    return validator.validate_prediction_accuracy(predictions, actuals)

def validate_spatial_model_accuracy(model_type: str, y_true: np.ndarray, y_pred: np.ndarray, spatial_consistency: bool = False, **kwargs) -> Dict[str, Any]:
    """Validate spatial model accuracy"""
    validator = ModelValidator()
    result = validator.validate_prediction_model(y_true, y_pred, f"spatial_{model_type}_model")
    
    # Add spatial-specific validation
    if spatial_consistency and len(y_true) > 1:
        # Check for spatial consistency (neighboring values should be similar)
        spatial_variance = np.var(y_true)
        if spatial_variance > 0:
            spatial_consistency_score = float(1 - np.var(y_true - y_pred) / spatial_variance)
        else:
            spatial_consistency_score = 1.0
        result['metrics']['spatial_consistency_score'] = spatial_consistency_score
    
    # Add accuracy score for spatial models
    if 'metrics' in result:
        # Calculate accuracy as 1 - normalized RMSE
        if np.std(y_true) > 0:
            accuracy_score = max(0, 1 - result['metrics']['rmse'] / np.std(y_true))
        else:
            accuracy_score = 1.0
        result['metrics']['accuracy_score'] = float(accuracy_score)
    
    return result

def validate_economic_model_accuracy(model_type: str, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> Dict[str, Any]:
    """Validate economic model accuracy"""
    validator = ModelValidator()
    
    # Use classification validation for decision models
    if model_type == 'decisions':
        result = validator.validate_classification_model(y_true, y_pred, f"economic_{model_type}_model")
    else:
        result = validator.validate_prediction_model(y_true, y_pred, f"economic_{model_type}_model")
    
    return result

def validate_yield_prediction_accuracy(y_true: np.ndarray, y_pred: np.ndarray, seasonal_analysis: bool = False, crop_stage: str = None, seasons: np.ndarray = None, **kwargs) -> Dict[str, Any]:
    """Validate yield prediction accuracy"""
    validator = ModelValidator()
    result = validator.validate_prediction_model(y_true, y_pred, "yield_model")
    
    # Add yield-specific metrics
    if 'metrics' in result:
        # Add percentage error metric
        if len(y_true) > 0 and np.any(y_true != 0):
            percentage_error = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
            result['metrics']['percentage_error'] = float(percentage_error)
        
        # Add bias metric
        bias = np.mean(y_pred - y_true)
        result['metrics']['bias'] = float(bias)
        
        # Add seasonal analysis if requested
        if seasonal_analysis and seasons is not None and len(seasons) == len(y_true):
            unique_seasons = np.unique(seasons)
            seasonal_metrics = {}
            seasonal_accuracy = 0.0
            valid_seasons = 0
            for season in unique_seasons:
                season_mask = seasons == season
                if np.sum(season_mask) > 0:
                    season_y_true = y_true[season_mask]
                    season_y_pred = y_pred[season_mask]
                    if len(season_y_true) > 0:
                        season_mae = mean_absolute_error(season_y_true, season_y_pred)
                        seasonal_metrics[f'{season}_mae'] = float(season_mae)
                        # Calculate seasonal accuracy
                        if np.std(season_y_true) > 0:
                            season_accuracy = max(0, 1 - season_mae / np.std(season_y_true))
                            seasonal_accuracy += season_accuracy
                            valid_seasons += 1
            result['seasonal_metrics'] = seasonal_metrics
            if valid_seasons > 0:
                result['metrics']['seasonal_accuracy'] = float(seasonal_accuracy / valid_seasons)
                # Find best and worst seasons
                best_season = max(seasonal_metrics.keys(), key=lambda k: seasonal_metrics[k])
                worst_season = min(seasonal_metrics.keys(), key=lambda k: seasonal_metrics[k])
                result['metrics']['best_season'] = best_season
                result['metrics']['worst_season'] = worst_season
        
        # Add stage-specific accuracy if crop_stage is provided
        if crop_stage is not None:
            if np.std(y_true) > 0:
                stage_accuracy = max(0, 1 - result['metrics']['mae'] / np.std(y_true))
            else:
                stage_accuracy = 1.0
            result['metrics']['stage_specific_accuracy'] = float(stage_accuracy)
    
    return result

def validate_autonomous_decision_accuracy(y_true: np.ndarray, y_pred: np.ndarray, confidence_scores: np.ndarray = None, operation_type: str = None, risk_scores: np.ndarray = None, **kwargs) -> Dict[str, Any]:
    """Validate autonomous decision accuracy"""
    validator = ModelValidator()
    result = validator.validate_classification_model(y_true, y_pred, "decision_model")
    
    # Add confidence correlation if confidence scores provided
    if confidence_scores is not None and len(confidence_scores) == len(y_true):
        # Calculate accuracy for each confidence level
        confidence_bins = np.linspace(0, 1, 6)  # 5 bins
        confidence_correlation = 0.0
        if len(confidence_scores) > 1:
            # Calculate correlation between confidence and accuracy
            correct_predictions = (y_true == y_pred).astype(float)
            confidence_correlation = np.corrcoef(confidence_scores, correct_predictions)[0, 1]
            if np.isnan(confidence_correlation):
                confidence_correlation = 0.0
        
        result['metrics']['confidence_correlation'] = float(confidence_correlation)
    
    # Add operation-specific accuracy if operation_type is provided
    if operation_type is not None:
        if 'accuracy' in result['metrics']:
            result['metrics']['operation_specific_accuracy'] = result['metrics']['accuracy']
    
    # Add risk assessment accuracy if risk scores provided
    if risk_scores is not None and len(risk_scores) == len(y_true):
        # Calculate risk assessment accuracy (correlation between risk and prediction errors)
        prediction_errors = np.abs(y_true.astype(float) - y_pred.astype(float))
        if len(risk_scores) > 1 and np.std(risk_scores) > 0 and np.std(prediction_errors) > 0:
            risk_correlation = np.corrcoef(risk_scores, prediction_errors)[0, 1]
            if np.isnan(risk_correlation):
                risk_correlation = 0.0
            result['metrics']['risk_assessment_accuracy'] = float(abs(risk_correlation))  # Higher is better
            
            # Calculate high and low risk accuracy
            high_risk_threshold = np.percentile(risk_scores, 75)  # Top 25% risk
            low_risk_threshold = np.percentile(risk_scores, 25)   # Bottom 25% risk
            
            high_risk_mask = risk_scores >= high_risk_threshold
            low_risk_mask = risk_scores <= low_risk_threshold
            
            if np.sum(high_risk_mask) > 0:
                high_risk_accuracy = np.mean(y_true[high_risk_mask] == y_pred[high_risk_mask])
                result['metrics']['high_risk_accuracy'] = float(high_risk_accuracy)
            
            if np.sum(low_risk_mask) > 0:
                low_risk_accuracy = np.mean(y_true[low_risk_mask] == y_pred[low_risk_mask])
                result['metrics']['low_risk_accuracy'] = float(low_risk_accuracy)
        else:
            result['metrics']['risk_assessment_accuracy'] = 0.0
            result['metrics']['high_risk_accuracy'] = 0.0
            result['metrics']['low_risk_accuracy'] = 0.0
    
    return result

def calculate_model_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    """Calculate comprehensive model metrics"""
    validator = ModelValidator()
    result = validator.validate_prediction_model(y_true, y_pred, "model")
    return result['metrics']

def cross_validate_model(model, X: np.ndarray, y: np.ndarray, cv: int = 5, **kwargs) -> Dict[str, Any]:
    """Perform cross-validation on a model"""
    validator = ModelValidator()
    return validator.cross_validate_model(model, X, y, cv)

if __name__ == "__main__":
    # Test the model validator
    print("Testing Model Validator...")
    
    # Generate sample data
    np.random.seed(42)
    y_true = np.random.normal(100, 10, 100)
    y_pred = y_true + np.random.normal(0, 2, 100)
    
    # Test prediction model validation
    result = validate_prediction_model(y_true, y_pred, "test_model")
    print(f"Prediction model validation: {result}")
    
    # Test classification model validation
    y_true_class = np.random.randint(0, 3, 100)
    y_pred_class = y_true_class + np.random.randint(-1, 2, 100)
    y_pred_class = np.clip(y_pred_class, 0, 2)
    
    result = validate_classification_model(y_true_class, y_pred_class, "test_classifier")
    print(f"Classification model validation: {result}")
