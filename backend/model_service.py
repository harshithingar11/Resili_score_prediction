"""
Model Service
Handles model loading, predictions, and feature engineering
"""

import os
import sys
import pandas as pd
import numpy as np
import joblib
import logging
from sklearn.preprocessing import LabelEncoder
from typing import Dict, List, Union, Any

# Add parent directory to path to import from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logger = logging.getLogger(__name__)

class ModelService:
    def __init__(self):
        """Initialize the model service"""
        self.models = {}
        self.scaler = None
        self.feature_names = None
        self.encoders = {}
        self.optimal_thresholds = {}
        self.model_metrics = {}
        self.best_model_name = None
        
        self.models_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
        self.reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports')
        
        self._load_models()
        self._load_metrics()
    
    def _load_models(self):
        """Load all trained models and artifacts"""
        try:
            logger.info("Loading models...")
            
            # Load feature names
            self.feature_names = joblib.load(os.path.join(self.models_dir, 'feature_names.pkl'))
            logger.info(f"Loaded {len(self.feature_names)} features")
            
            # Load scaler
            self.scaler = joblib.load(os.path.join(self.models_dir, 'scaler.pkl'))
            logger.info("Loaded scaler")
            
            # Load encoders
            encoder_files = {
                'seasonal_spending_pattern': 'encoder_seasonal_spending_pattern.pkl',
                'stress_indicator_level': 'encoder_stress_indicator_level.pkl',
                'risk_trajectory': 'encoder_risk_trajectory.pkl'
            }
            
            for col, filename in encoder_files.items():
                filepath = os.path.join(self.models_dir, filename)
                if os.path.exists(filepath):
                    self.encoders[col] = joblib.load(filepath)
                    logger.info(f"Loaded encoder for {col}")
            
            # Load models
            model_files = {
                'Logistic Regression': 'logistic_regression_model.pkl',
                'Random Forest': 'random_forest_model.pkl',
                'Gradient Boosting': 'gradient_boosting_model.pkl',
                'XGBoost': 'xgboost_model.pkl',
                'LightGBM': 'lightgbm_model.pkl'
            }
            
            for model_name, filename in model_files.items():
                filepath = os.path.join(self.models_dir, filename)
                if os.path.exists(filepath):
                    self.models[model_name] = joblib.load(filepath)
                    logger.info(f"Loaded model: {model_name}")
            
            # Load optimal thresholds
            thresholds_path = os.path.join(self.models_dir, 'optimal_thresholds.pkl')
            if os.path.exists(thresholds_path):
                self.optimal_thresholds = joblib.load(thresholds_path)
                logger.info("Loaded optimal thresholds")
            
            logger.info(f"Successfully loaded {len(self.models)} models")
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            raise
    
    def _load_metrics(self):
        """Load model performance metrics"""
        try:
            # Model name mapping to handle case sensitivity
            # CSV names -> Actual model dictionary keys
            model_name_map = {
                'Lightgbm': 'LightGBM',
                'lightgbm': 'LightGBM',
                'LightGBM': 'LightGBM',
                'Xgboost': 'XGBoost',
                'xgboost': 'XGBoost',
                'XGBoost': 'XGBoost',
                'Gradient Boosting': 'Gradient Boosting',
                'Random Forest': 'Random Forest',
                'Logistic Regression': 'Logistic Regression'
            }
            
            # Try to load test results with Recall metrics
            # For credit risk, we prioritize RECALL to minimize false negatives (missed defaulters)
            results_path = os.path.join(self.reports_dir, 'test_results.csv')
            if os.path.exists(results_path):
                df = pd.read_csv(results_path)
                self.model_metrics = df.to_dict('records')
                # Select best model based on RECALL (most important for credit risk)
                best_model_row = df.loc[df['Recall'].idxmax()]
                raw_model_name = best_model_row['Model']
                # Normalize model name
                self.best_model_name = model_name_map.get(raw_model_name, raw_model_name)
                logger.info(f"Best model (by Recall): {self.best_model_name} with Recall={best_model_row['Recall']:.4f}")
            else:
                # Default to LightGBM (highest recall in our tests)
                self.best_model_name = 'LightGBM'
                logger.warning("No test results found, defaulting to LightGBM (best Recall)")
                
        except Exception as e:
            logger.error(f"Error loading metrics: {str(e)}")
            self.best_model_name = 'LightGBM'  # Default to best Recall model
    
    def is_ready(self) -> bool:
        """Check if models are loaded and ready"""
        return len(self.models) > 0 and self.scaler is not None
    
    def get_models_info(self) -> Dict:
        """Get information about loaded models"""
        feature_list = self.feature_names
        if isinstance(feature_list, np.ndarray):
            feature_list = feature_list.tolist()
        elif not isinstance(feature_list, list):
            feature_list = list(feature_list) if feature_list is not None else []
        
        return {
            'models_loaded': list(self.models.keys()),
            'best_model': self.best_model_name,
            'features_count': len(self.feature_names) if self.feature_names else 0,
            'feature_names': feature_list,
            'total_models': len(self.models)
        }
    
    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate engineered features from basic inputs"""
        n = len(df)
        np.random.seed(42)  # For reproducibility
        
        # Merchant interaction features (default/average values for new predictions)
        df['merchant_risk_score'] = 0.3  # Low-medium risk default
        df['merchant_diversity_index'] = 0.5  # Moderate diversity
        df['high_risk_merchant_ratio'] = 0.1  # Low risky merchant usage
        df['merchant_loyalty_score'] = 0.7  # Good loyalty
        
        # Transaction behavioral features
        df['transaction_volatility'] = 0.25  # Moderate volatility
        df['avg_transaction_amount'] = df.get('MonthlyIncome', 6500) * 0.15  # 15% of income
        df['transaction_frequency_30d'] = 15  # Average frequency
        df['late_night_transaction_ratio'] = 0.05  # Minimal late-night transactions
        df['weekend_transaction_ratio'] = 0.25  # Normal weekend usage
        
        # Credit behavior drift indicators
        df['credit_behavior_drift'] = 0.15  # Minimal drift
        df['spending_acceleration'] = 1.0  # Stable spending
        df['credit_utilization_trend'] = 0.0  # No trend
        df['repayment_consistency_score'] = 0.8  # Good consistency
        
        # PineLabs Credit+ specific features
        df['emi_to_income_ratio'] = df.get('DebtRatio', 0.4) * 0.5  # Derived from debt ratio
        df['days_since_last_transaction'] = 3  # Recent activity
        df['credit_limit_utilization_velocity'] = 0.0  # Stable utilization
        # Missed payment probability based on delinquency history
        df['missed_payment_probability'] = (
            df.get('NumberOfTimes90DaysLate', 0) * 0.3 +
            df.get('NumberOfTime60-89DaysPastDueNotWorse', 0) * 0.2 +
            df.get('NumberOfTime30-59DaysPastDueNotWorse', 0) * 0.1
        ).clip(0, 1) * 0.1
        
        # Behavioral anomaly scores
        df['sudden_spending_spike'] = 0  # No spike
        df['location_anomaly_score'] = 0.1  # Minimal anomaly
        df['payment_time_anomaly'] = 0.15  # Normal patterns
        
        # Social & external factors
        df['employment_stability_score'] = 0.7  # Good stability
        df['seasonal_spending_pattern'] = 'stable'  # Default pattern
        df['digital_engagement_score'] = 0.6  # Moderate engagement
        
        # Early warning indicators
        df['stress_indicator_level'] = 'low'  # Default to low stress
        df['financial_health_score'] = 0.65  # Moderate health
        df['risk_trajectory'] = 'stable'  # Default trajectory
        
        # Composite risk scores
        df['composite_risk_score'] = (
            0.3 * df['merchant_risk_score'] + 
            0.25 * df['credit_behavior_drift'] +
            0.2 * df['transaction_volatility'] +
            0.15 * df['missed_payment_probability'] +
            0.1 * (1 - df['repayment_consistency_score'])
        )
        
        # Interaction features
        df['debt_behavior_interaction'] = df.get('DebtRatio', 0.4) * df['credit_behavior_drift']
        df['age_risk_adjusted'] = df.get('age', 45) * (1 + df['credit_behavior_drift'])
        
        return df
    
    def _preprocess_data(self, data: Union[Dict, pd.DataFrame]) -> pd.DataFrame:
        """Preprocess input data for prediction"""
        # Convert dict to DataFrame if needed
        if isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            df = data.copy()
        
        # Handle missing values in basic features
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                median_value = df[col].median() if len(df) > 1 else 0
                df[col].fillna(median_value, inplace=True)
        
        # Engineer additional features if they don't exist
        missing_features = set(self.feature_names) - set(df.columns)
        if missing_features:
            print(f"[DEBUG] Generating {len(missing_features)} engineered features")
            print(f"[DEBUG] Current columns ({len(df.columns)}): {list(df.columns)}")
            df = self._engineer_features(df)
            print(f"[DEBUG] After engineering ({len(df.columns)}): {list(df.columns)}")
            logger.info(f"Generating {len(missing_features)} engineered features")
            logger.info(f"Current columns: {list(df.columns)}")
            logger.info(f"After engineering: {list(df.columns)}")
        
        # Encode categorical features
        categorical_cols = ['seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']
        
        print(f"[DEBUG] Encoding categorical features...")
        for col in categorical_cols:
            if col in df.columns:
                print(f"[DEBUG] Found column: {col}")
                if col in self.encoders:
                    try:
                        df[col + '_encoded'] = self.encoders[col].transform(df[col].astype(str))
                        print(f"[DEBUG] Encoded {col} successfully")
                        logger.info(f"Encoded {col}")
                    except Exception as e:
                        # If unknown category, use default value (0)
                        print(f"[DEBUG] Error encoding {col}: {e}, using default value 0")
                        logger.warning(f"Error encoding {col}: {e}, using default value 0")
                        df[col + '_encoded'] = 0
                else:
                    # Fallback encoding if encoder not available
                    print(f"[DEBUG] No encoder for {col}, using default value 0")
                    logger.warning(f"No encoder for {col}, using default value 0")
                    df[col + '_encoded'] = 0
            else:
                print(f"[DEBUG] Column {col} not found in dataframe")
        
        print(f"[DEBUG] After encoding, columns ({len(df.columns)}): {list(df.columns)}")
        logger.info(f"After encoding, columns: {list(df.columns)}")
        logger.info(f"Required features: {len(self.feature_names)}")
        missing_still = set(self.feature_names) - set(df.columns)
        if missing_still:
            print(f"[DEBUG] Still missing features after encoding: {missing_still}")
            logger.error(f"Still missing features after engineering: {missing_still}")
        
        # Select only the features used in training
        X = df[self.feature_names].copy()
        
        return X
    
    def predict(
        self,
        data: Union[Dict, pd.DataFrame],
        model_choice: str = 'best',
        include_probability: bool = True,
        include_explanation: bool = False
    ) -> Dict[str, Any]:
        """
        Make predictions on input data
        
        Args:
            data: Customer data as dict or DataFrame
            model_choice: 'best', 'ensemble', or specific model name
            include_probability: Include probability scores
            include_explanation: Include feature contributions
        
        Returns:
            Dictionary with predictions and additional info
        """
        try:
            # Preprocess data
            X = self._preprocess_data(data)
            
            # Select model(s)
            if model_choice == 'best':
                models_to_use = {self.best_model_name: self.models[self.best_model_name]}
            elif model_choice == 'ensemble':
                models_to_use = self.models
            elif model_choice in self.models:
                models_to_use = {model_choice: self.models[model_choice]}
            else:
                raise ValueError(f"Invalid model choice: {model_choice}")
            
            # Make predictions
            results = {}
            
            for model_name, model in models_to_use.items():
                # Scale data for Logistic Regression
                if model_name == 'Logistic Regression':
                    X_scaled = self.scaler.transform(X)
                    pred_proba = model.predict_proba(X_scaled)[:, 1]
                else:
                    pred_proba = model.predict_proba(X)[:, 1]
                
                # Get optimal threshold for this model
                threshold_dict = self.optimal_thresholds.get(model_name, {})
                # Use Youden's threshold (balanced recall & precision)
                # threshold_recall=0.1 (too aggressive, flags everyone)
                # threshold_youden=0.45 (balanced - recommended for production)
                # threshold_f1=0.75 (conservative, may miss some defaulters)
                threshold = threshold_dict.get('threshold_youden', 0.5) if isinstance(threshold_dict, dict) else threshold_dict
                
                # Make binary prediction with optimal threshold
                pred = (pred_proba >= threshold).astype(int)
                
                model_result = {
                    'prediction': int(pred[0]) if len(pred) == 1 else pred.tolist(),
                    'risk_level': self._get_risk_level(pred_proba[0] if len(pred) == 1 else pred_proba),
                    'threshold': float(threshold)
                }
                
                if include_probability:
                    model_result['probability'] = float(pred_proba[0]) if len(pred) == 1 else pred_proba.tolist()
                    model_result['confidence'] = self._calculate_confidence(pred_proba[0] if len(pred) == 1 else pred_proba)
                
                results[model_name] = model_result
            
            # If ensemble, combine results
            if model_choice == 'ensemble':
                avg_proba = np.mean([r['probability'] for r in results.values()])
                avg_threshold = np.mean([r['threshold'] for r in results.values()])
                ensemble_pred = int(avg_proba >= avg_threshold)
                
                return {
                    'model_used': 'Ensemble',
                    'prediction': ensemble_pred,
                    'probability': float(avg_proba),
                    'risk_level': self._get_risk_level(avg_proba),
                    'confidence': self._calculate_confidence(avg_proba),
                    'individual_models': results
                }
            else:
                # Single model result
                model_name = list(models_to_use.keys())[0]
                result = results[model_name]
                result['model_used'] = model_name
                return result
                
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise
    
    def _get_risk_level(self, probability: float) -> str:
        """Determine risk level based on probability"""
        if probability < 0.3:
            return 'Low'
        elif probability < 0.6:
            return 'Medium'
        elif probability < 0.8:
            return 'High'
        else:
            return 'Very High'
    
    def _calculate_confidence(self, probability: float) -> str:
        """Calculate confidence level"""
        # Confidence is how far from 0.5 (uncertain) the probability is
        distance_from_uncertain = abs(probability - 0.5)
        confidence_score = distance_from_uncertain * 2  # Scale to 0-1
        
        if confidence_score < 0.3:
            return 'Low'
        elif confidence_score < 0.6:
            return 'Medium'
        else:
            return 'High'
    
    def predict_batch(self, file, model_choice: str = 'best') -> Dict[str, Any]:
        """Make batch predictions from uploaded file"""
        try:
            # Read file
            df = pd.read_csv(file)
            
            # Make predictions
            result = self.predict(
                data=df,
                model_choice=model_choice,
                include_probability=True,
                include_explanation=False
            )
            
            return {
                'total_records': len(df),
                'predictions': result
            }
            
        except Exception as e:
            logger.error(f"Batch prediction error: {str(e)}")
            raise
    
    def get_available_visualizations(self) -> List[Dict[str, str]]:
        """Get list of available visualization images"""
        visualizations = []
        
        # Define descriptions and categories for known visualizations
        viz_metadata = {
            'roc_curves': {
                'description': 'Receiver Operating Characteristic curves comparing all models',
                'category': 'Performance'
            },
            'test_roc_curve': {
                'description': 'ROC curve for the best model on test set',
                'category': 'Performance'
            },
            'test_best_model_roc': {
                'description': 'Best model ROC curve with optimal threshold',
                'category': 'Performance'
            },
            'precision_recall_curves': {
                'description': 'Precision-Recall curves for all models',
                'category': 'Performance'
            },
            'test_precision_recall_curve': {
                'description': 'Precision-Recall curve for test set',
                'category': 'Performance'
            },
            'confusion_matrix_comparison': {
                'description': 'Confusion matrices comparing all models',
                'category': 'Confusion Matrix'
            },
            'test_confusion_matrix': {
                'description': 'Confusion matrix for test set predictions',
                'category': 'Confusion Matrix'
            },
            'test_all_confusion_matrices': {
                'description': 'All models confusion matrices on test set',
                'category': 'Confusion Matrix'
            },
            'test_metrics_comparison': {
                'description': 'Comparison of key metrics across all models',
                'category': 'Analysis'
            },
            'feature_importance': {
                'description': 'Top features ranked by importance',
                'category': 'Analysis'
            },
            'shap_importance': {
                'description': 'SHAP feature importance values',
                'category': 'Analysis'
            },
            'shap_summary': {
                'description': 'SHAP summary plot showing feature impacts',
                'category': 'Analysis'
            },
            'recall_improvement': {
                'description': 'Recall improvement with threshold optimization',
                'category': 'Analysis'
            },
            'cost_savings_comparison': {
                'description': 'Cost-benefit analysis of model predictions',
                'category': 'Analysis'
            },
            'threshold_cost_curve': {
                'description': 'Threshold vs cost curve optimization',
                'category': 'Analysis'
            }
        }
        
        if os.path.exists(self.reports_dir):
            for filename in os.listdir(self.reports_dir):
                if filename.endswith('.png'):
                    base_name = filename.replace('.png', '')
                    metadata = viz_metadata.get(base_name, {
                        'description': 'Model visualization',
                        'category': 'General'
                    })
                    
                    visualizations.append({
                        'filename': filename,
                        'name': base_name.replace('_', ' ').title(),
                        'url': f'/api/visualizations/{filename}',
                        'description': metadata['description'],
                        'category': metadata['category']
                    })
        
        return visualizations
    
    def get_visualization_path(self, filename: str) -> str:
        """Get full path to visualization file"""
        return os.path.join(self.reports_dir, filename)
    
    def get_model_metrics(self) -> Dict:
        """Get model performance metrics"""
        return {
            'metrics': self.model_metrics,
            'best_model': self.best_model_name
        }
    
    def get_feature_importance(self, model_name: str = 'best') -> Dict:
        """Get feature importance from model"""
        try:
            if model_name == 'best':
                model_name = self.best_model_name
            
            if model_name not in self.models:
                raise ValueError(f"Model not found: {model_name}")
            
            model = self.models[model_name]
            
            # Get feature importance based on model type
            if hasattr(model, 'feature_importances_'):
                importances = model.feature_importances_
            elif hasattr(model, 'coef_'):
                importances = np.abs(model.coef_[0])
            else:
                return {'error': 'Model does not support feature importance'}
            
            # Create sorted list of features and importance
            feature_importance = [
                {'feature': feat, 'importance': float(imp)}
                for feat, imp in zip(self.feature_names, importances)
            ]
            feature_importance = sorted(feature_importance, key=lambda x: x['importance'], reverse=True)
            
            return {
                'model': model_name,
                'features': feature_importance[:20]  # Top 20 features
            }
            
        except Exception as e:
            logger.error(f"Error getting feature importance: {str(e)}")
            raise
