"""
ResiliScore - Real-Time Credit Risk Prediction Script
Inference engine for trained ResiliScore models

This script loads trained models and makes predictions on new data.
"""

import pandas as pd
import numpy as np
import joblib
import json
import warnings
warnings.filterwarnings('ignore')

class ResiliScorePredictor:
    """
    ResiliScore prediction engine for credit risk assessment
    """
    
    def __init__(self, model_path='models/'):
        """
        Initialize the predictor by loading trained models and preprocessing artifacts
        
        Args:
            model_path: Path to directory containing saved models
        """
        self.model_path = model_path
        self.models = {}
        self.scaler = None
        self.feature_names = None
        self.encoders = {}
        
        print("Initializing ResiliScore Prediction Engine...")
        self._load_artifacts()
    
    def _load_artifacts(self):
        """Load all necessary models and preprocessing artifacts"""
        try:
            # Load scaler
            self.scaler = joblib.load(f'{self.model_path}scaler.pkl')
            print("✓ Scaler loaded")
            
            # Load feature names
            self.feature_names = joblib.load(f'{self.model_path}feature_names.pkl')
            print(f"✓ Feature names loaded ({len(self.feature_names)} features)")
            
            # Load encoders
            encoder_files = ['seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']
            for encoder_name in encoder_files:
                try:
                    self.encoders[encoder_name] = joblib.load(f'{self.model_path}encoder_{encoder_name}.pkl')
                except:
                    pass
            print(f"✓ Encoders loaded ({len(self.encoders)} encoders)")
            
            # Load models
            model_files = {
                'Logistic Regression': 'logistic_regression_model.pkl',
                'Random Forest': 'random_forest_model.pkl',
                'Gradient Boosting': 'gradient_boosting_model.pkl',
                'XGBoost': 'xgboost_model.pkl',
                'LightGBM': 'lightgbm_model.pkl'
            }
            
            for name, filename in model_files.items():
                try:
                    self.models[name] = joblib.load(f'{self.model_path}{filename}')
                    print(f"✓ {name} model loaded")
                except:
                    print(f"⚠ {name} model not found")
            
            print(f"\n✓ ResiliScore engine initialized with {len(self.models)} models")
            
        except Exception as e:
            print(f"Error loading artifacts: {e}")
            raise
    
    def preprocess_input(self, data):
        """
        Preprocess input data for prediction
        
        Args:
            data: DataFrame or dict containing input features
            
        Returns:
            Preprocessed DataFrame ready for prediction
        """
        # Convert dict to DataFrame if needed
        if isinstance(data, dict):
            data = pd.DataFrame([data])
        
        df = data.copy()
        
        # Handle missing values
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
        
        # Encode categorical variables
        for col_name, encoder in self.encoders.items():
            if col_name in df.columns:
                df[col_name + '_encoded'] = encoder.transform(df[col_name].astype(str))
        
        # Ensure all required features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = 0  # Default value for missing features
        
        # Select only the features used during training
        df = df[self.feature_names]
        
        return df
    
    def predict_single(self, data, model_name='LightGBM', return_proba=True):
        """
        Make prediction for a single data point
        
        Args:
            data: Dict or DataFrame with input features
            model_name: Name of the model to use for prediction
            return_proba: If True, return probability; else return binary prediction
            
        Returns:
            Prediction result (probability or class)
        """
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not available. Choose from: {list(self.models.keys())}")
        
        # Preprocess input
        X = self.preprocess_input(data)
        
        # Make prediction
        model = self.models[model_name]
        
        if return_proba:
            # Return probability of default (class 1)
            return model.predict_proba(X)[0, 1]
        else:
            return model.predict(X)[0]
    
    def predict_batch(self, data, model_name='LightGBM'):
        """
        Make predictions for multiple data points
        
        Args:
            data: DataFrame with input features
            model_name: Name of the model to use for prediction
            
        Returns:
            DataFrame with predictions and probabilities
        """
        if model_name not in self.models:
            raise ValueError(f"Model '{model_name}' not available. Choose from: {list(self.models.keys())}")
        
        # Preprocess input
        X = self.preprocess_input(data)
        
        # Make predictions
        model = self.models[model_name]
        predictions = model.predict(X)
        probabilities = model.predict_proba(X)[:, 1]
        
        # Create results DataFrame
        results = pd.DataFrame({
            'prediction': predictions,
            'default_probability': probabilities,
            'risk_level': pd.cut(probabilities, bins=[0, 0.3, 0.6, 1.0], 
                                labels=['Low', 'Medium', 'High'])
        })
        
        return results
    
    def predict_ensemble(self, data, models=None):
        """
        Make ensemble prediction using multiple models
        
        Args:
            data: Dict or DataFrame with input features
            models: List of model names to use (default: all available models)
            
        Returns:
            Dict with ensemble prediction and individual model predictions
        """
        if models is None:
            models = list(self.models.keys())
        
        # Preprocess input
        X = self.preprocess_input(data)
        
        # Get predictions from each model
        predictions = {}
        probabilities = []
        
        for model_name in models:
            if model_name in self.models:
                model = self.models[model_name]
                proba = model.predict_proba(X)[0, 1]
                predictions[model_name] = proba
                probabilities.append(proba)
        
        # Calculate ensemble prediction (average)
        ensemble_proba = np.mean(probabilities)
        ensemble_prediction = 1 if ensemble_proba >= 0.5 else 0
        
        # Determine risk level
        if ensemble_proba < 0.3:
            risk_level = 'Low'
        elif ensemble_proba < 0.6:
            risk_level = 'Medium'
        else:
            risk_level = 'High'
        
        return {
            'ensemble_probability': ensemble_proba,
            'ensemble_prediction': ensemble_prediction,
            'risk_level': risk_level,
            'individual_predictions': predictions
        }
    
    def generate_risk_report(self, data, model_name='LightGBM'):
        """
        Generate comprehensive risk assessment report
        
        Args:
            data: Dict or DataFrame with input features
            model_name: Name of the model to use
            
        Returns:
            Dict with detailed risk assessment
        """
        # Get ensemble prediction
        ensemble_result = self.predict_ensemble(data)
        
        # Extract key risk indicators from input
        if isinstance(data, dict):
            input_df = pd.DataFrame([data])
        else:
            input_df = data.copy()
        
        risk_indicators = {}
        
        # Extract important features
        key_features = [
            'merchant_risk_score', 'transaction_volatility', 'credit_behavior_drift',
            'composite_risk_score', 'financial_health_score', 'emi_to_income_ratio',
            'missed_payment_probability', 'repayment_consistency_score'
        ]
        
        for feature in key_features:
            if feature in input_df.columns:
                risk_indicators[feature] = float(input_df[feature].iloc[0])
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            ensemble_result['ensemble_probability'], 
            risk_indicators
        )
        
        return {
            'overall_assessment': {
                'default_probability': ensemble_result['ensemble_probability'],
                'risk_level': ensemble_result['risk_level'],
                'recommendation': recommendations['action']
            },
            'model_predictions': ensemble_result['individual_predictions'],
            'risk_indicators': risk_indicators,
            'detailed_recommendations': recommendations['details']
        }
    
    def _generate_recommendations(self, probability, indicators):
        """Generate actionable recommendations based on risk assessment"""
        
        recommendations = {
            'action': '',
            'details': []
        }
        
        # Determine primary action
        if probability < 0.3:
            recommendations['action'] = 'APPROVE - Low Risk'
            recommendations['details'].append('Customer shows strong credit behavior')
            recommendations['details'].append('Consider offering premium credit products')
        elif probability < 0.6:
            recommendations['action'] = 'REVIEW - Medium Risk'
            recommendations['details'].append('Manual review recommended')
            recommendations['details'].append('Consider additional verification')
        else:
            recommendations['action'] = 'DECLINE/MONITOR - High Risk'
            recommendations['details'].append('High probability of default detected')
            recommendations['details'].append('Consider declining or reducing credit limit')
        
        # Specific recommendations based on indicators
        if indicators.get('transaction_volatility', 0) > 0.5:
            recommendations['details'].append('⚠ High transaction volatility detected')
        
        if indicators.get('credit_behavior_drift', 0) > 0.5:
            recommendations['details'].append('⚠ Significant credit behavior drift observed')
        
        if indicators.get('emi_to_income_ratio', 0) > 0.4:
            recommendations['details'].append('⚠ High EMI-to-income ratio')
        
        if indicators.get('repayment_consistency_score', 1) < 0.5:
            recommendations['details'].append('⚠ Inconsistent repayment pattern')
        
        return recommendations


def main():
    """
    Example usage of ResiliScore predictor
    """
    print("=" * 80)
    print("ResiliScore - Credit Risk Prediction Demo")
    print("=" * 80)
    
    # Initialize predictor
    predictor = ResiliScorePredictor()
    
    # Example: Single prediction
    print("\n" + "=" * 80)
    print("Example 1: Single Customer Prediction")
    print("=" * 80)
    
    sample_customer = {
        'age': 45,
        'MonthlyIncome': 5000,
        'DebtRatio': 0.35,
        'NumberOfOpenCreditLinesAndLoans': 8,
        'NumberOfDependents': 2,
        'merchant_risk_score': 0.25,
        'transaction_volatility': 0.3,
        'credit_behavior_drift': 0.15,
        'composite_risk_score': 0.28,
        'financial_health_score': 0.75,
        'emi_to_income_ratio': 0.25,
        'missed_payment_probability': 0.05,
        'repayment_consistency_score': 0.85,
        'seasonal_spending_pattern': 'stable',
        'stress_indicator_level': 'low',
        'risk_trajectory': 'stable'
    }
    
    # Get risk report
    risk_report = predictor.generate_risk_report(sample_customer)
    
    print(f"\nOverall Assessment:")
    print(f"  Default Probability: {risk_report['overall_assessment']['default_probability']:.2%}")
    print(f"  Risk Level: {risk_report['overall_assessment']['risk_level']}")
    print(f"  Recommendation: {risk_report['overall_assessment']['recommendation']}")
    
    print(f"\nModel Predictions:")
    for model, prob in risk_report['model_predictions'].items():
        print(f"  {model}: {prob:.2%}")
    
    print(f"\nKey Risk Indicators:")
    for indicator, value in risk_report['risk_indicators'].items():
        print(f"  {indicator}: {value:.3f}")
    
    print(f"\nRecommendations:")
    for rec in risk_report['detailed_recommendations']:
        print(f"  • {rec}")
    
    print("\n" + "=" * 80)
    print("✓ Prediction Complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
