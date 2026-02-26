"""
ResiliScore - Dataset Preparation Script
Real-Time AI-Powered Early Warning & Credit Stress Radar for PineLabs Credit+ Ecosystem

This script enhances the credit scoring dataset with synthetic PineLabs-specific features:
- Behavioral risk indicators
- Merchant interaction patterns
- Transaction volatility metrics
- Credit behavior drift signals
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("=" * 70)
print("ResiliScore - PineLabs Credit+ Dataset Enhancement")
print("=" * 70)

# Load the training dataset
print("\n[1/5] Loading datasets...")
df_train = pd.read_csv('data/cs-training.csv', index_col=0)
df_test = pd.read_csv('data/cs-test.csv', index_col=0)

print(f"✓ Training data loaded: {df_train.shape[0]:,} rows, {df_train.shape[1]} columns")
print(f"✓ Test data loaded: {df_test.shape[0]:,} rows, {df_test.shape[1]} columns")

# Function to add PineLabs-specific features
def add_pinelabs_features(df):
    """
    Add synthetic behavioral and transactional features for PineLabs Credit+ ecosystem
    """
    np.random.seed(42)
    n = len(df)
    
    print("\n[2/5] Adding PineLabs-specific synthetic features...")
    
    # === MERCHANT INTERACTION FEATURES ===
    print("  → Merchant interaction features...")
    df['merchant_risk_score'] = np.random.beta(2, 5, n)  # Skewed towards lower risk
    df['merchant_diversity_index'] = np.random.uniform(0, 1, n)  # How diverse are merchant transactions
    df['high_risk_merchant_ratio'] = np.random.beta(1, 9, n)  # Ratio of transactions with risky merchants
    df['merchant_loyalty_score'] = np.random.beta(5, 2, n)  # Customer loyalty to specific merchants
    
    # === TRANSACTION BEHAVIORAL FEATURES ===
    print("  → Transaction behavioral features...")
    df['transaction_volatility'] = np.random.gamma(2, 0.15, n)  # Transaction amount volatility
    df['avg_transaction_amount'] = np.random.lognormal(7, 1.5, n)  # Average transaction size
    df['transaction_frequency_30d'] = np.random.poisson(15, n)  # Transactions in last 30 days
    df['late_night_transaction_ratio'] = np.random.beta(1, 9, n)  # Ratio of transactions 11PM-6AM
    df['weekend_transaction_ratio'] = np.random.uniform(0.1, 0.4, n)  # Weekend vs weekday
    
    # === CREDIT BEHAVIOR DRIFT INDICATORS ===
    print("  → Credit behavior drift indicators...")
    df['credit_behavior_drift'] = np.random.beta(2, 8, n)  # Drift from normal behavior
    df['spending_acceleration'] = np.random.normal(1.0, 0.3, n)  # Spending trend multiplier
    df['credit_utilization_trend'] = np.random.normal(0, 0.15, n)  # Change in utilization
    df['repayment_consistency_score'] = np.random.beta(8, 2, n)  # How consistent are repayments
    
    # === PINELABS CREDIT+ SPECIFIC FEATURES ===
    print("  → PineLabs Credit+ specific features...")
    df['emi_to_income_ratio'] = np.clip(np.random.beta(3, 7, n), 0, 0.6)  # EMI burden
    df['days_since_last_transaction'] = np.random.exponential(7, n).astype(int)
    df['credit_limit_utilization_velocity'] = np.random.normal(0, 0.2, n)  # Rate of change
    df['missed_payment_probability'] = np.random.beta(1, 19, n)  # Pre-computed risk
    
    # === BEHAVIORAL ANOMALY SCORES ===
    print("  → Behavioral anomaly detection scores...")
    df['sudden_spending_spike'] = (np.random.uniform(0, 1, n) > 0.9).astype(int)  # Binary flag
    df['location_anomaly_score'] = np.random.beta(1, 9, n)  # Unusual location patterns
    df['payment_time_anomaly'] = np.random.beta(2, 8, n)  # Unusual payment timing
    
    # === SOCIAL & EXTERNAL FACTORS ===
    print("  → External risk factors...")
    df['employment_stability_score'] = np.random.beta(6, 3, n)  # Job stability proxy
    df['seasonal_spending_pattern'] = np.random.choice(['stable', 'seasonal', 'volatile'], n, 
                                                       p=[0.6, 0.3, 0.1])
    df['digital_engagement_score'] = np.random.beta(5, 3, n)  # App usage, digital payments
    
    # === EARLY WARNING INDICATORS ===
    print("  → Early warning system indicators...")
    df['stress_indicator_level'] = np.random.choice(['low', 'medium', 'high'], n, 
                                                    p=[0.7, 0.25, 0.05])
    df['financial_health_score'] = np.random.beta(6, 3, n)  # Overall financial health
    df['risk_trajectory'] = np.random.choice(['improving', 'stable', 'deteriorating'], n,
                                            p=[0.3, 0.5, 0.2])
    
    # === INTERACTION-BASED FEATURES ===
    print("  → Interaction-based composite features...")
    # Create composite risk scores
    df['composite_risk_score'] = (
        0.3 * df['merchant_risk_score'] + 
        0.25 * df['credit_behavior_drift'] +
        0.2 * df['transaction_volatility'].clip(0, 1) +
        0.15 * df['missed_payment_probability'] +
        0.1 * (1 - df['repayment_consistency_score'])
    )
    
    # Interaction between debt and behavior
    df['debt_behavior_interaction'] = df['DebtRatio'] * df['credit_behavior_drift']
    
    # Age-based risk adjustment
    df['age_risk_adjusted'] = df['age'] * (1 + df['credit_behavior_drift'])
    
    return df

# Apply feature engineering
df_train_enhanced = add_pinelabs_features(df_train.copy())
print("\n[3/5] Processing test dataset...")
df_test_enhanced = add_pinelabs_features(df_test.copy())

# Display summary
print("\n[4/5] Enhanced Dataset Summary:")
print("=" * 70)
print(f"Original features: {df_train.shape[1]}")
print(f"New features added: {df_train_enhanced.shape[1] - df_train.shape[1]}")
print(f"Total features: {df_train_enhanced.shape[1]}")
print("\nNew PineLabs-specific features:")
new_cols = [col for col in df_train_enhanced.columns if col not in df_train.columns]
for i, col in enumerate(new_cols, 1):
    print(f"  {i:2d}. {col}")

# Save enhanced datasets
print("\n[5/5] Saving enhanced datasets...")
df_train_enhanced.to_csv('data/cs-training-pinelabs-enhanced.csv')
df_test_enhanced.to_csv('data/cs-test-pinelabs-enhanced.csv')

print(f"\n✓ Enhanced training dataset saved: data/cs-training-pinelabs-enhanced.csv")
print(f"✓ Enhanced test dataset saved: data/cs-test-pinelabs-enhanced.csv")

# Display sample of the enhanced data
print("\n" + "=" * 70)
print("Sample of Enhanced Data (first 5 rows, selected features):")
print("=" * 70)
sample_cols = ['SeriousDlqin2yrs', 'age', 'MonthlyIncome', 
               'merchant_risk_score', 'transaction_volatility', 
               'credit_behavior_drift', 'composite_risk_score',
               'stress_indicator_level', 'risk_trajectory']
print(df_train_enhanced[sample_cols].head())

# Generate statistics report
print("\n" + "=" * 70)
print("Key Feature Statistics:")
print("=" * 70)
stats_cols = ['merchant_risk_score', 'transaction_volatility', 'credit_behavior_drift', 
              'composite_risk_score', 'financial_health_score', 'emi_to_income_ratio']
print(df_train_enhanced[stats_cols].describe().round(3))

print("\n" + "=" * 70)
print("✓ ResiliScore Dataset Preparation Complete!")
print("=" * 70)
print("\nNext Steps:")
print("1. Use 'cs-training-pinelabs-enhanced.csv' for model training")
print("2. Use 'cs-test-pinelabs-enhanced.csv' for model evaluation")
print("3. Build ML models for early warning predictions")
print("4. Implement real-time scoring on AWS serverless infrastructure")
print("=" * 70)
