"""
ResiliScore - Model Training & Evaluation Script
Real-Time AI-Powered Early Warning & Credit Stress Radar for PineLabs Credit+ Ecosystem

This script trains multiple ML models for credit risk prediction using the enhanced dataset.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, confusion_matrix, roc_auc_score, 
                            roc_curve, precision_recall_curve, average_precision_score,
                            f1_score, recall_score, precision_score)
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
import joblib
import warnings
warnings.filterwarnings('ignore')

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

print("=" * 80)
print("ResiliScore - AI-Powered Credit Risk Prediction Model Training")
print("=" * 80)

# ===========================
# 1. LOAD ENHANCED DATASETS
# ===========================
print("\n[1/9] Loading enhanced datasets...")
df_train = pd.read_csv('data/cs-training-pinelabs-enhanced.csv', index_col=0)
df_test = pd.read_csv('data/cs-test-pinelabs-enhanced.csv', index_col=0)

print(f"✓ Training data: {df_train.shape[0]:,} rows × {df_train.shape[1]} columns")
print(f"✓ Test data: {df_test.shape[0]:,} rows × {df_test.shape[1]} columns")

# Check target distribution
print(f"\nTarget Distribution (Training):")
print(df_train['SeriousDlqin2yrs'].value_counts())
print(f"Default Rate: {df_train['SeriousDlqin2yrs'].mean():.2%}")

# ===========================
# 2. DATA PREPROCESSING
# ===========================
print("\n[2/9] Data preprocessing...")

def preprocess_data(df, is_train=True):
    """
    Preprocess the dataset: handle missing values, encode categoricals
    """
    df = df.copy()
    
    # Handle missing values in numerical columns
    numerical_cols = df.select_dtypes(include=[np.number]).columns
    for col in numerical_cols:
        if df[col].isnull().sum() > 0:
            df[col].fillna(df[col].median(), inplace=True)
    
    # Encode categorical variables
    categorical_cols = ['seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']
    
    label_encoders = {}
    for col in categorical_cols:
        if col in df.columns:
            le = LabelEncoder()
            df[col + '_encoded'] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le
            if is_train:
                # Save encoder for later use
                joblib.dump(le, f'models/encoder_{col}.pkl')
    
    return df, label_encoders

# Create models directory
import os
os.makedirs('models', exist_ok=True)
os.makedirs('reports', exist_ok=True)

df_train_processed, encoders = preprocess_data(df_train, is_train=True)
df_test_processed, _ = preprocess_data(df_test, is_train=False)

print("✓ Missing values handled")
print("✓ Categorical variables encoded")

# ===========================
# 3. FEATURE SELECTION
# ===========================
print("\n[3/9] Feature selection...")

# Separate features and target
target = 'SeriousDlqin2yrs'
exclude_cols = [target, 'seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']
feature_cols = [col for col in df_train_processed.columns if col not in exclude_cols]

X_train_full = df_train_processed[feature_cols]
y_train_full = df_train_processed[target]

X_test = df_test_processed[feature_cols]
# Check if test set has target labels
has_test_labels = target in df_test_processed.columns and df_test_processed[target].notna().sum() > 0
if has_test_labels:
    y_test = df_test_processed[target]
else:
    y_test = None
    print("  Note: Test set does not contain labels (typical for competition datasets)")

# Split training data for validation
X_train, X_val, y_train, y_val = train_test_split(
    X_train_full, y_train_full, test_size=0.2, random_state=42, stratify=y_train_full
)

print(f"✓ Training set: {X_train.shape[0]:,} samples")
print(f"✓ Validation set: {X_val.shape[0]:,} samples")
print(f"✓ Test set: {X_test.shape[0]:,} samples")
print(f"✓ Features selected: {len(feature_cols)}")

# ===========================
# 4. FEATURE SCALING
# ===========================
print("\n[4/9] Feature scaling...")

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
X_test_scaled = scaler.transform(X_test)

# Save scaler
joblib.dump(scaler, 'models/scaler.pkl')
print("✓ Features standardized and scaler saved")

# ===========================
# 5. MODEL TRAINING
# ===========================
print("\n[5/9] Training multiple models with class balancing...")

models = {}

# 5.1 Logistic Regression (Baseline)
print("\n  → Training Logistic Regression...")
lr_model = LogisticRegression(max_iter=1000, random_state=42, class_weight='balanced')
lr_model.fit(X_train_scaled, y_train)
models['Logistic Regression'] = lr_model
print(f"    ✓ Training AUC: {roc_auc_score(y_train, lr_model.predict_proba(X_train_scaled)[:, 1]):.4f}")

# 5.2 Random Forest
print("\n  → Training Random Forest...")
rf_model = RandomForestClassifier(
    n_estimators=200,
    max_depth=15,
    min_samples_split=20,
    min_samples_leaf=10,
    random_state=42,
    class_weight='balanced',
    n_jobs=-1
)
rf_model.fit(X_train, y_train)
models['Random Forest'] = rf_model
print(f"    ✓ Training AUC: {roc_auc_score(y_train, rf_model.predict_proba(X_train)[:, 1]):.4f}")

# 5.3 Gradient Boosting
print("\n  → Training Gradient Boosting...")
gb_model = GradientBoostingClassifier(
    n_estimators=200,
    learning_rate=0.1,
    max_depth=5,
    min_samples_split=20,
    min_samples_leaf=10,
    random_state=42
)
gb_model.fit(X_train, y_train)
models['Gradient Boosting'] = gb_model
print(f"    ✓ Training AUC: {roc_auc_score(y_train, gb_model.predict_proba(X_train)[:, 1]):.4f}")

# 5.4 XGBoost (with scale_pos_weight for imbalanced data)
print("\n  → Training XGBoost...")
pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
xgb_model = XGBClassifier(
    n_estimators=200,
    learning_rate=0.1,
    max_depth=6,
    min_child_weight=5,
    gamma=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    scale_pos_weight=pos_weight,
    random_state=42,
    eval_metric='logloss'
)
xgb_model.fit(X_train, y_train)
models['XGBoost'] = xgb_model
print(f"    ✓ Training AUC: {roc_auc_score(y_train, xgb_model.predict_proba(X_train)[:, 1]):.4f}")
print(f"    ✓ Scale pos_weight: {pos_weight:.2f}")

# 5.5 LightGBM
print("\n  → Training LightGBM...")
lgbm_model = LGBMClassifier(
    n_estimators=200,
    learning_rate=0.1,
    max_depth=6,
    num_leaves=31,
    min_child_samples=20,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    class_weight='balanced',
    verbose=-1
)
lgbm_model.fit(X_train, y_train)
models['LightGBM'] = lgbm_model
print(f"    ✓ Training AUC: {roc_auc_score(y_train, lgbm_model.predict_proba(X_train)[:, 1]):.4f}")

# ===========================
# 6. MODEL EVALUATION
# ===========================
print("\n[6/9] Evaluating models on validation set...")

validation_results = []

for name, model in models.items():
    # Predict on validation set
    if name == 'Logistic Regression':
        y_pred_proba = model.predict_proba(X_val_scaled)[:, 1]
        y_pred = model.predict(X_val_scaled)
    else:
        y_pred_proba = model.predict_proba(X_val)[:, 1]
        y_pred = model.predict(X_val)
    
    # Calculate metrics
    auc = roc_auc_score(y_val, y_pred_proba)
    avg_precision = average_precision_score(y_val, y_pred_proba)
    
    validation_results.append({
        'Model': name,
        'AUC-ROC': auc,
        'Avg Precision': avg_precision
    })
    
    print(f"\n{name}:")
    print(f"  AUC-ROC: {auc:.4f}")
    print(f"  Average Precision: {avg_precision:.4f}")

# Create results dataframe
results_df = pd.DataFrame(validation_results).sort_values('AUC-ROC', ascending=False)
print("\n" + "=" * 80)
print("Validation Results Summary:")
print("=" * 80)
print(results_df.to_string(index=False))

# ===========================
# 6.5. THRESHOLD OPTIMIZATION
# ===========================
print("\n[6.5/9] Optimizing decision thresholds for imbalanced data...")
print("\n⚠ IMPORTANT: Default threshold (0.5) is NOT optimal for imbalanced data!")
print(f"   Default rate in training: {y_train.mean():.2%}\n")

def find_optimal_threshold(y_true, y_pred_proba, metric='f1'):
    """Find optimal threshold based on different metrics"""
    thresholds = np.arange(0.1, 0.9, 0.05)
    scores = []
    
    for threshold in thresholds:
        y_pred = (y_pred_proba >= threshold).astype(int)
        
        if metric == 'f1':
            score = f1_score(y_true, y_pred)
        elif metric == 'recall':
            score = recall_score(y_true, y_pred)
        elif metric == 'precision':
            score = precision_score(y_true, y_pred)
        elif metric == 'youden':
            # Youden's J statistic = TPR - FPR
            tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
            tpr = tp / (tp + fn)
            fpr = fp / (fp + tn)
            score = tpr - fpr
        
        scores.append(score)
    
    optimal_idx = np.argmax(scores)
    return thresholds[optimal_idx], scores[optimal_idx]

# Find optimal thresholds for each model
optimal_thresholds = {}

for name, model in models.items():
    # Get predictions
    if name == 'Logistic Regression':
        y_val_proba = model.predict_proba(X_val_scaled)[:, 1]
    else:
        y_val_proba = model.predict_proba(X_val)[:, 1]
    
    # Find optimal thresholds for different metrics
    thresh_f1, score_f1 = find_optimal_threshold(y_val, y_val_proba, 'f1')
    thresh_recall, score_recall = find_optimal_threshold(y_val, y_val_proba, 'recall')
    thresh_youden, score_youden = find_optimal_threshold(y_val, y_val_proba, 'youden')
    
    # Use default threshold
    y_val_pred_default = (y_val_proba >= 0.5).astype(int)
    recall_default = recall_score(y_val, y_val_pred_default)
    precision_default = precision_score(y_val, y_val_pred_default)
    f1_default = f1_score(y_val, y_val_pred_default)
    
    # Use F1-optimized threshold
    y_val_pred_opt = (y_val_proba >= thresh_f1).astype(int)
    recall_opt = recall_score(y_val, y_val_pred_opt)
    precision_opt = precision_score(y_val, y_val_pred_opt)
    f1_opt = f1_score(y_val, y_val_pred_opt)
    
    optimal_thresholds[name] = {
        'threshold_f1': thresh_f1,
        'threshold_recall': thresh_recall,
        'threshold_youden': thresh_youden
    }
    
    print(f"\n{name}:")
    print(f"  Default Threshold (0.5):")
    print(f"    Recall: {recall_default:.4f}, Precision: {precision_default:.4f}, F1: {f1_default:.4f}")
    print(f"  Optimized Threshold ({thresh_f1:.2f}):")
    print(f"    Recall: {recall_opt:.4f}, Precision: {precision_opt:.4f}, F1: {f1_opt:.4f}")
    print(f"  ✅ Recall improvement: {((recall_opt - recall_default) / recall_default * 100):+.1f}%")

# Save optimal thresholds
joblib.dump(optimal_thresholds, 'models/optimal_thresholds.pkl')
print("\n✓ Optimal thresholds saved to models/optimal_thresholds.pkl")

# ===========================
# 7. TEST SET EVALUATION WITH OPTIMIZED THRESHOLD
# ===========================
print("\n[7/9] Evaluating best model on test set...")

# Select best model based on validation AUC
best_model_name = results_df.iloc[0]['Model']
best_model = models[best_model_name]

# Get the optimal threshold for best model
best_model_optimal_thresh = optimal_thresholds[best_model_name]['threshold_f1']
best_model_recall_thresh = optimal_thresholds[best_model_name]['threshold_recall']

print(f"\nBest Model: {best_model_name}")

# Predict on test set
if best_model_name == 'Logistic Regression':
    y_test_pred_proba = best_model.predict_proba(X_test_scaled)[:, 1]
    y_test_pred = best_model.predict(X_test_scaled)
else:
    y_test_pred_proba = best_model.predict_proba(X_test)[:, 1]
    y_test_pred = best_model.predict(X_test)

# Initialize variables for final summary
optimal_thresh = best_model_optimal_thresh
recall_default = 0.0
recall_opt = 0.0
precision_default = 0.0
precision_opt = 0.0
test_auc = 0.0

# Calculate test metrics only if we have labels
if has_test_labels:
    test_auc = roc_auc_score(y_test, y_test_pred_proba)
    test_avg_precision = average_precision_score(y_test, y_test_pred_proba)

    print(f"\n📊 Test Set Performance - {best_model_name}")
    print("=" * 80)
    print(f"  AUC-ROC: {test_auc:.4f}")
    print(f"  Average Precision: {test_avg_precision:.4f}")

    # Evaluate at default threshold
    print(f"\n🔹 At Default Threshold (0.5):")
    y_test_pred_default = (y_test_pred_proba >= 0.5).astype(int)
    recall_default = recall_score(y_test, y_test_pred_default)
    precision_default = precision_score(y_test, y_test_pred_default)
    f1_default = f1_score(y_test, y_test_pred_default)
    
    print(f"  Recall (Defaulters caught): {recall_default:.2%}")
    print(f"  Precision: {precision_default:.4f}")
    print(f"  F1-Score: {f1_default:.4f}")
    print(f"  ⚠ Missing {(1-recall_default)*100:.1f}% of defaulters!")
    
    # Evaluate at optimized threshold
    optimal_thresh = optimal_thresholds[best_model_name]['threshold_f1']
    print(f"\n✅ At Optimized Threshold ({optimal_thresh:.2f}):")
    y_test_pred_opt = (y_test_pred_proba >= optimal_thresh).astype(int)
    recall_opt = recall_score(y_test, y_test_pred_opt)
    precision_opt = precision_score(y_test, y_test_pred_opt)
    f1_opt = f1_score(y_test, y_test_pred_opt)
    
    print(f"  Recall (Defaulters caught): {recall_opt:.2%}")
    print(f"  Precision: {precision_opt:.4f}")
    print(f"  F1-Score: {f1_opt:.4f}")
    print(f"  ✅ Catching {recall_opt*100:.1f}% of defaulters!")
    print(f"  📈 Recall improvement: {((recall_opt - recall_default) / recall_default * 100):+.1f}%")

    print("\n" + "=" * 80)
    print("DETAILED CLASSIFICATION REPORT (Optimized Threshold)")
    print("=" * 80)
    print(classification_report(y_test, y_test_pred_opt, 
                                target_names=['No Default', 'Default'],
                                digits=4))

    print("\n" + "=" * 80)
    print("CONFUSION MATRIX (Optimized Threshold)")
    print("=" * 80)
    cm = confusion_matrix(y_test, y_test_pred_opt)
    print(cm)
    print(f"\nTrue Negatives:  {cm[0,0]:,}")
    print(f"False Positives: {cm[0,1]:,}")
    print(f"False Negatives: {cm[1,0]:,}")
    print(f"True Positives:  {cm[1,1]:,}")
else:
    print(f"\nTest predictions generated for {len(y_test_pred_proba)} samples")
    print(f"  (Evaluation metrics not available - test set has no labels)")

# ===========================
# 8. SAVE MODELS & RESULTS
# ===========================
print("\n[8/9] Saving models and results...")

# Save all models
for name, model in models.items():
    model_filename = f"models/{name.replace(' ', '_').lower()}_model.pkl"
    joblib.dump(model, model_filename)
    print(f"✓ Saved: {model_filename}")

# Save feature names
joblib.dump(feature_cols, 'models/feature_names.pkl')
print("✓ Saved: models/feature_names.pkl")

# Save validation results
results_df.to_csv('reports/validation_results.csv', index=False)
print("✓ Saved: reports/validation_results.csv")

# Save test predictions
test_predictions = pd.DataFrame({
    'probability': y_test_pred_proba,
    'prediction': y_test_pred
})
test_predictions.to_csv('reports/test_predictions.csv', index=False)
print("✓ Saved: reports/test_predictions.csv")

# ===========================
# 9. VISUALIZATION
# ===========================
print("\n[9/9] Generating visualizations...")

# 9.1 Feature Importance (for tree-based models)
if best_model_name in ['Random Forest', 'XGBoost', 'LightGBM', 'Gradient Boosting']:
    plt.figure(figsize=(12, 8))
    
    if hasattr(best_model, 'feature_importances_'):
        importances = best_model.feature_importances_
        indices = np.argsort(importances)[-20:]  # Top 20 features
        
        plt.barh(range(len(indices)), importances[indices])
        plt.yticks(range(len(indices)), [feature_cols[i] for i in indices])
        plt.xlabel('Feature Importance')
        plt.title(f'Top 20 Feature Importances - {best_model_name}')
        plt.tight_layout()
        plt.savefig('reports/feature_importance.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: reports/feature_importance.png")
        plt.close()

# 9.2 ROC Curve Comparison
plt.figure(figsize=(10, 8))
for name, model in models.items():
    if name == 'Logistic Regression':
        y_val_proba = model.predict_proba(X_val_scaled)[:, 1]
    else:
        y_val_proba = model.predict_proba(X_val)[:, 1]
    
    fpr, tpr, _ = roc_curve(y_val, y_val_proba)
    auc = roc_auc_score(y_val, y_val_proba)
    plt.plot(fpr, tpr, label=f'{name} (AUC = {auc:.3f})')

plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curves - Model Comparison')
plt.legend(loc='lower right')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('reports/roc_curves.png', dpi=300, bbox_inches='tight')
print("✓ Saved: reports/roc_curves.png")
plt.close()

# 9.3 Precision-Recall Curve
plt.figure(figsize=(10, 8))
for name, model in models.items():
    if name == 'Logistic Regression':
        y_val_proba = model.predict_proba(X_val_scaled)[:, 1]
    else:
        y_val_proba = model.predict_proba(X_val)[:, 1]
    
    precision, recall, _ = precision_recall_curve(y_val, y_val_proba)
    avg_prec = average_precision_score(y_val, y_val_proba)
    plt.plot(recall, precision, label=f'{name} (AP = {avg_prec:.3f})')

plt.xlabel('Recall')
plt.ylabel('Precision')
plt.title('Precision-Recall Curves - Model Comparison')
plt.legend(loc='upper right')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('reports/precision_recall_curves.png', dpi=300, bbox_inches='tight')
print("✓ Saved: reports/precision_recall_curves.png")
plt.close()

# 9.4 Confusion Matrix Heatmap (only if test labels are available)
if has_test_labels:
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['No Default', 'Default'],
                yticklabels=['No Default', 'Default'])
    plt.ylabel('Actual')
    plt.xlabel('Predicted')
    plt.title(f'Confusion Matrix - {best_model_name} (Test Set)')
    plt.tight_layout()
    plt.savefig('reports/confusion_matrix.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/confusion_matrix.png")
    plt.close()

# ===========================
# FINAL SUMMARY
# ===========================
print("\n" + "=" * 80)
print("✅ RES ILISCORE MODEL TRAINING COMPLETE!")
print("=" * 80)
print(f"\n🏆 Best Model: {best_model_name}")
print(f"   Validation AUC-ROC: {results_df.iloc[0]['AUC-ROC']:.4f}")
if has_test_labels:
    print(f"   Test AUC-ROC: {test_auc:.4f}")
    print(f"\n📊 Test Set Performance:")
    print(f"   Default Threshold (0.5): Recall={recall_default:.2%}, Precision={precision_default:.4f}")
    print(f"   Optimized Threshold ({optimal_thresh:.2f}): Recall={recall_opt:.2%}, Precision={precision_opt:.4f}")
    print(f"   🎯 Recall Improvement: {((recall_opt - recall_default) / recall_default * 100):+.1f}%")
else:
    print(f"   Test predictions: {len(y_test_pred_proba):,} samples")
    print(f"\n📊 Validation showed:")
    print(f"   Optimized threshold ({optimal_thresh:.2f}) significantly improves recall")

print(f"\n⚙ Model Optimization:")
print(f"   ✅ Class weights applied to handle {y_train.mean():.2%} default rate")
print(f"   ✅ Threshold optimization for production deployment")
print(f"   ✅ Scale_pos_weight={pos_weight:.2f} for XGBoost")

print(f"\n💾 Saved Artifacts:")
print(f"   📁 models/ - Trained models and preprocessing artifacts")
print(f"   📁 reports/ - Validation results and predictions")
print(f"   📊 reports/*.png - Performance visualizations")
print(f"   🎯 models/optimal_thresholds.pkl - Optimized thresholds")

print(f"\n🚀 Production Deployment Notes:")
print(f"   • Use optimized threshold ({optimal_thresh:.2f}) instead of 0.5")
if has_test_labels:
    print(f"   • Expected recall: {recall_opt:.1%} (catching {recall_opt:.1%} of defaulters)")
else:
    print(f"   • Threshold optimized on validation set")
print(f"   • Monitor false positive rate in production")
print(f"   • Consider A/B testing threshold values")

print(f"\n🔍 Key Insights:")
print(f"   ⚠ Highly imbalanced data ({y_train.mean():.2%} default rate)")
if has_test_labels:
    print(f"   ✅ ROC-AUC = {test_auc:.4f} indicates strong model")
    print(f"   ✅ Threshold optimization increased recall by {((recall_opt - recall_default) / recall_default * 100):+.1f}%")
else:
    print(f"   ✅ ROC-AUC = {results_df.iloc[0]['AUC-ROC']:.4f} indicates strong model")
    print(f"   ✅ Threshold optimization applied for better recall")
print(f"   💡 In credit risk, missing defaulters is worse than false alarms")

print(f"\n📋 Next Steps:")
print(f"   1. Review model performance metrics in reports/")
print(f"   2. Adjust threshold based on business cost of FN vs FP")
print(f"   3. Deploy with monitoring and alerting")
print(f"   4. Set up periodic model retraining pipeline")
print(f"   5. Implement real-time inference with predict_credit_risk.py")

print("\n" + "=" * 80)
print("🎯 MODEL READY FOR PRODUCTION DEPLOYMENT")
print("=" * 80)
