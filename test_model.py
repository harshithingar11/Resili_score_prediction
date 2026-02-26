"""
ResiliScore - Model Testing & Evaluation Script
Comprehensive testing with ROC-AUC, Accuracy, Confusion Matrix, and Performance Metrics

This script loads trained models and evaluates them on the test set with detailed visualizations.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    roc_auc_score,
    roc_curve, 
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    precision_recall_curve,
    average_precision_score
)
import joblib
import warnings
warnings.filterwarnings('ignore')

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

print("=" * 80)
print("ResiliScore - Model Testing & Evaluation")
print("=" * 80)

# ===========================
# 1. LOAD TEST DATA
# ===========================
print("\n[Step 1/6] Loading test data...")
df_test = pd.read_csv('data/cs-test-pinelabs-enhanced.csv', index_col=0)
print(f"✓ Test data loaded: {df_test.shape[0]:,} rows × {df_test.shape[1]} columns")

# Check if test set has labels
has_labels = 'SeriousDlqin2yrs' in df_test.columns and df_test['SeriousDlqin2yrs'].notna().sum() > 0

if has_labels:
    print(f"✓ Test labels available: {df_test['SeriousDlqin2yrs'].notna().sum():,} samples")
    print(f"  Default Rate: {df_test['SeriousDlqin2yrs'].mean():.2%}")
else:
    print("ℹ Test labels not available - using training data holdout for evaluation")
    # Load training data and create a test split
    df_train_full = pd.read_csv('data/cs-training-pinelabs-enhanced.csv', index_col=0)
    
    # Use 20% of training data as evaluation set
    _, df_test_eval = train_test_split(
        df_train_full, 
        test_size=0.2, 
        random_state=42, 
        stratify=df_train_full['SeriousDlqin2yrs']
    )
    
    # Store original test data for later predictions
    df_test_original = df_test.copy()
    df_test = df_test_eval
    has_labels = True
    print(f"✓ Evaluation data: {df_test.shape[0]:,} rows × {df_test.shape[1]} columns")
    print(f"  Default Rate: {df_test['SeriousDlqin2yrs'].mean():.2%}")

# ===========================
# 2. LOAD TRAINED MODELS
# ===========================
print("\n[Step 2/6] Loading trained models...")

models = {}
model_files = [
    'logistic_regression_model.pkl',
    'random_forest_model.pkl',
    'gradient_boosting_model.pkl',
    'xgboost_model.pkl',
    'lightgbm_model.pkl'
]

for model_file in model_files:
    try:
        model_name = model_file.replace('_model.pkl', '').replace('_', ' ').title()
        models[model_name] = joblib.load(f'models/{model_file}')
        print(f"✓ Loaded: {model_name}")
    except Exception as e:
        print(f"✗ Failed to load {model_name}: {str(e)}")

# Load feature names and scaler
feature_names = joblib.load('models/feature_names.pkl')
scaler = joblib.load('models/scaler.pkl')
print(f"✓ Loaded feature names ({len(feature_names)} features) and scaler")

# ===========================
# 3. PREPARE TEST DATA
# ===========================
print("\n[Step 3/6] Preparing test data...")

# Handle missing values
numeric_cols = df_test.select_dtypes(include=[np.number]).columns
for col in numeric_cols:
    if df_test[col].isnull().sum() > 0:
        df_test[col].fillna(df_test[col].median(), inplace=True)

# Encode categorical features (same as training)
categorical_cols = ['seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']

for col in categorical_cols:
    if col in df_test.columns:
        try:
            # Load the encoder that was saved during training
            encoder = joblib.load(f'models/encoder_{col}.pkl')
            df_test[col + '_encoded'] = encoder.transform(df_test[col].astype(str))
            print(f"✓ Encoded: {col}")
        except Exception as e:
            print(f"✗ Could not encode {col}: {str(e)}")
            # If encoder fails, create a simple encoding
            le = LabelEncoder()
            df_test[col + '_encoded'] = le.fit_transform(df_test[col].astype(str))

# Prepare features
target = 'SeriousDlqin2yrs'
X_test = df_test[feature_names].copy()

if has_labels:
    y_test = df_test[target].values
else:
    y_test = None

# Scale features for Logistic Regression
X_test_scaled = scaler.transform(X_test)
print(f"✓ Test features prepared: {X_test.shape[0]:,} samples × {X_test.shape[1]} features")

# ===========================
# 4. GENERATE PREDICTIONS
# ===========================
print("\n[Step 4/6] Generating predictions...")

predictions = {}
probabilities = {}

for model_name, model in models.items():
    try:
        if model_name == 'Logistic Regression':
            pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            pred = model.predict(X_test_scaled)
        else:
            pred_proba = model.predict_proba(X_test)[:, 1]
            pred = model.predict(X_test)
        
        predictions[model_name] = pred
        probabilities[model_name] = pred_proba
        print(f"✓ Predictions generated for {model_name}")
    except Exception as e:
        print(f"✗ Error with {model_name}: {str(e)}")

# ===========================
# 5. EVALUATE MODELS
# ===========================
if has_labels:
    print("\n[Step 5/6] Evaluating model performance...")
    print("\n" + "=" * 80)
    print("MODEL PERFORMANCE METRICS")
    print("=" * 80)
    
    results = []
    
    for model_name in models.keys():
        if model_name not in predictions:
            continue
            
        y_pred = predictions[model_name]
        y_pred_proba = probabilities[model_name]
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_pred_proba)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        avg_precision = average_precision_score(y_test, y_pred_proba)
        
        results.append({
            'Model': model_name,
            'Accuracy': accuracy,
            'ROC-AUC': roc_auc,
            'Precision': precision,
            'Recall': recall,
            'F1-Score': f1,
            'Avg Precision': avg_precision
        })
        
        print(f"\n{model_name}:")
        print(f"  Accuracy:      {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"  ROC-AUC:       {roc_auc:.4f}")
        print(f"  Precision:     {precision:.4f}")
        print(f"  Recall:        {recall:.4f}")
        print(f"  F1-Score:      {f1:.4f}")
        print(f"  Avg Precision: {avg_precision:.4f}")
    
    # Create results dataframe
    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values('ROC-AUC', ascending=False)
    
    print("\n" + "=" * 80)
    print("RESULTS SUMMARY (Sorted by ROC-AUC)")
    print("=" * 80)
    print(results_df.to_string(index=False))
    
    # Save results
    results_df.to_csv('reports/test_results.csv', index=False)
    print("\n✓ Results saved to reports/test_results.csv")
    
    # Best model
    best_model_name = results_df.iloc[0]['Model']
    best_model_auc = results_df.iloc[0]['ROC-AUC']
    print(f"\n🏆 Best Model: {best_model_name} (ROC-AUC: {best_model_auc:.4f})")
    
else:
    print("\n[Step 5/6] Skipping evaluation - no labels available")
    best_model_name = list(models.keys())[0]  # Use first model for predictions
    results_df = None

# ===========================
# 6. VISUALIZATIONS
# ===========================
print("\n[Step 6/6] Generating visualizations...")

if has_labels:
    # 6.1 ROC Curve for all models
    plt.figure(figsize=(12, 8))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    for i, model_name in enumerate(models.keys()):
        if model_name not in probabilities:
            continue
        
        y_pred_proba = probabilities[model_name]
        fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
        auc = roc_auc_score(y_test, y_pred_proba)
        
        plt.plot(fpr, tpr, linewidth=2.5, label=f'{model_name} (AUC = {auc:.4f})', 
                color=colors[i % len(colors)])
    
    plt.plot([0, 1], [0, 1], 'k--', linewidth=2, label='Random Classifier (AUC = 0.5000)')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12, fontweight='bold')
    plt.ylabel('True Positive Rate', fontsize=12, fontweight='bold')
    plt.title('ROC Curves - All Models Comparison', fontsize=14, fontweight='bold', pad=20)
    plt.legend(loc='lower right', fontsize=10, framealpha=0.9)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.tight_layout()
    plt.savefig('reports/test_roc_curve.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_roc_curve.png")
    plt.close()
    
    # 6.2 ROC Curve for Best Model (Zoomed)
    best_pred_proba = probabilities[best_model_name]
    fpr, tpr, thresholds = roc_curve(y_test, best_pred_proba)
    auc = roc_auc_score(y_test, best_pred_proba)
    
    plt.figure(figsize=(10, 8))
    plt.plot(fpr, tpr, linewidth=3, label=f'{best_model_name} (AUC = {auc:.4f})', color='#2ca02c')
    plt.plot([0, 1], [0, 1], 'k--', linewidth=2, label='Random Classifier')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12, fontweight='bold')
    plt.ylabel('True Positive Rate', fontsize=12, fontweight='bold')
    plt.title(f'ROC Curve - {best_model_name}', fontsize=14, fontweight='bold', pad=20)
    plt.legend(loc='lower right', fontsize=11, framealpha=0.9)
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # Add optimal threshold point
    optimal_idx = np.argmax(tpr - fpr)
    optimal_threshold = thresholds[optimal_idx]
    plt.plot(fpr[optimal_idx], tpr[optimal_idx], 'ro', markersize=10, 
            label=f'Optimal Threshold = {optimal_threshold:.3f}')
    plt.legend(loc='lower right', fontsize=11, framealpha=0.9)
    
    plt.tight_layout()
    plt.savefig('reports/test_best_model_roc.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_best_model_roc.png")
    plt.close()
    
    # 6.3 Confusion Matrix for Best Model
    best_pred = predictions[best_model_name]
    cm = confusion_matrix(y_test, best_pred)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True,
                square=True, linewidths=2, linecolor='white',
                xticklabels=['No Default (0)', 'Default (1)'],
                yticklabels=['No Default (0)', 'Default (1)'],
                annot_kws={'size': 16, 'weight': 'bold'})
    
    plt.ylabel('Actual', fontsize=12, fontweight='bold')
    plt.xlabel('Predicted', fontsize=12, fontweight='bold')
    plt.title(f'Confusion Matrix - {best_model_name}\nTest Set Performance', 
             fontsize=14, fontweight='bold', pad=20)
    
    # Add accuracy text
    accuracy = accuracy_score(y_test, best_pred)
    plt.text(0.5, -0.15, f'Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)', 
            ha='center', transform=plt.gca().transAxes, fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('reports/test_confusion_matrix.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_confusion_matrix.png")
    plt.close()
    
    # 6.4 Confusion Matrix for ALL Models
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.ravel()
    
    for i, model_name in enumerate(models.keys()):
        if model_name not in predictions:
            continue
        
        y_pred = predictions[model_name]
        cm = confusion_matrix(y_test, y_pred)
        accuracy = accuracy_score(y_test, y_pred)
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                   square=True, linewidths=1, linecolor='white',
                   xticklabels=['No Default', 'Default'],
                   yticklabels=['No Default', 'Default'],
                   ax=axes[i], annot_kws={'size': 12, 'weight': 'bold'})
        
        axes[i].set_title(f'{model_name}\nAccuracy: {accuracy:.4f}', 
                         fontsize=11, fontweight='bold')
        axes[i].set_ylabel('Actual', fontweight='bold')
        axes[i].set_xlabel('Predicted', fontweight='bold')
    
    # Hide extra subplot
    if len(models) < 6:
        axes[5].axis('off')
    
    plt.suptitle('Confusion Matrices - All Models', fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig('reports/test_all_confusion_matrices.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_all_confusion_matrices.png")
    plt.close()
    
    # 6.5 Precision-Recall Curve
    plt.figure(figsize=(12, 8))
    
    for i, model_name in enumerate(models.keys()):
        if model_name not in probabilities:
            continue
        
        y_pred_proba = probabilities[model_name]
        precision, recall, _ = precision_recall_curve(y_test, y_pred_proba)
        avg_prec = average_precision_score(y_test, y_pred_proba)
        
        plt.plot(recall, precision, linewidth=2.5, 
                label=f'{model_name} (AP = {avg_prec:.4f})',
                color=colors[i % len(colors)])
    
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('Recall', fontsize=12, fontweight='bold')
    plt.ylabel('Precision', fontsize=12, fontweight='bold')
    plt.title('Precision-Recall Curves - All Models', fontsize=14, fontweight='bold', pad=20)
    plt.legend(loc='upper right', fontsize=10, framealpha=0.9)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.tight_layout()
    plt.savefig('reports/test_precision_recall_curve.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_precision_recall_curve.png")
    plt.close()
    
    # 6.6 Performance Metrics Comparison
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    
    metrics = ['Accuracy', 'ROC-AUC', 'Precision', 'Recall', 'F1-Score', 'Avg Precision']
    
    for i, metric in enumerate(metrics):
        ax = axes[i // 3, i % 3]
        data = results_df.sort_values(metric, ascending=True)
        colors_bar = ['#2ca02c' if x == best_model_name else '#1f77b4' for x in data['Model']]
        
        ax.barh(data['Model'], data[metric], color=colors_bar, alpha=0.8, edgecolor='black', linewidth=1.5)
        ax.set_xlabel(metric, fontweight='bold', fontsize=11)
        ax.set_title(f'{metric} Comparison', fontweight='bold', fontsize=12)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Add value labels
        for j, (idx, row) in enumerate(data.iterrows()):
            ax.text(row[metric], j, f' {row[metric]:.4f}', 
                   va='center', fontsize=9, fontweight='bold')
    
    plt.suptitle('Model Performance Metrics Comparison', fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig('reports/test_metrics_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: reports/test_metrics_comparison.png")
    plt.close()
    
    # 6.7 Classification Report for Best Model
    print("\n" + "=" * 80)
    print(f"DETAILED CLASSIFICATION REPORT - {best_model_name}")
    print("=" * 80)
    print(classification_report(y_test, best_pred, 
                                target_names=['No Default (0)', 'Default (1)'],
                                digits=4))
    
    # Save classification report
    report_dict = classification_report(y_test, best_pred,
                                       target_names=['No Default (0)', 'Default (1)'],
                                       output_dict=True)
    report_df = pd.DataFrame(report_dict).transpose()
    report_df.to_csv('reports/test_classification_report.csv')
    print("✓ Saved: reports/test_classification_report.csv")

else:
    print("ℹ Skipping visualizations - no test labels available")

# Save all predictions
print("\n" + "=" * 80)
print("SAVING PREDICTIONS")
print("=" * 80)

predictions_df = pd.DataFrame(index=df_test.index)
for model_name in models.keys():
    if model_name in probabilities:
        predictions_df[f'{model_name}_probability'] = probabilities[model_name]
        predictions_df[f'{model_name}_prediction'] = predictions[model_name]

predictions_df.to_csv('reports/evaluation_predictions.csv')
print(f"✓ Saved evaluation predictions: reports/evaluation_predictions.csv")
print(f"  ({len(predictions_df)} samples × {len(predictions_df.columns)} columns)")

# Also generate predictions for original test set if it was different
if 'df_test_original' in locals():
    print("\nGenerating predictions for original test set...")
    
    # Prepare original test data
    df_test_pred = df_test_original.copy()
    
    # Handle missing values
    numeric_cols = df_test_pred.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df_test_pred[col].isnull().sum() > 0:
            df_test_pred[col].fillna(df_test_pred[col].median(), inplace=True)
    
    # Encode categorical features
    categorical_cols = ['seasonal_spending_pattern', 'stress_indicator_level', 'risk_trajectory']
    for col in categorical_cols:
        if col in df_test_pred.columns:
            try:
                encoder = joblib.load(f'models/encoder_{col}.pkl')
                df_test_pred[col + '_encoded'] = encoder.transform(df_test_pred[col].astype(str))
            except:
                le = LabelEncoder()
                df_test_pred[col + '_encoded'] = le.fit_transform(df_test_pred[col].astype(str))
    
    X_test_pred = df_test_pred[feature_names].copy()
    X_test_pred_scaled = scaler.transform(X_test_pred)
    
    predictions_original = pd.DataFrame(index=df_test_pred.index)
    for model_name, model in models.items():
        if model_name == 'Logistic Regression':
            pred_proba = model.predict_proba(X_test_pred_scaled)[:, 1]
            pred = model.predict(X_test_pred_scaled)
        else:
            pred_proba = model.predict_proba(X_test_pred)[:, 1]
            pred = model.predict(X_test_pred)
        
        predictions_original[f'{model_name}_probability'] = pred_proba
        predictions_original[f'{model_name}_prediction'] = pred
    
    predictions_original.to_csv('reports/test_set_predictions.csv')
    print(f"✓ Saved test set predictions: reports/test_set_predictions.csv")
    print(f"  ({len(predictions_original)} samples × {len(predictions_original.columns)} columns)")

# ===========================
# FINAL SUMMARY
# ===========================
print("\n" + "=" * 80)
print("✓ TESTING COMPLETE!")
print("=" * 80)

if has_labels and results_df is not None:
    print(f"\n🏆 Best Performing Model: {best_model_name}")
    print(f"   ROC-AUC Score: {best_model_auc:.4f}")
    print(f"   Accuracy: {results_df.iloc[0]['Accuracy']:.4f}")
    
    print("\n📊 Generated Visualizations:")
    print("   • test_roc_curve.png - ROC curves for all models")
    print("   • test_best_model_roc.png - Best model ROC with optimal threshold")
    print("   • test_confusion_matrix.png - Best model confusion matrix")
    print("   • test_all_confusion_matrices.png - All models confusion matrices")
    print("   • test_precision_recall_curve.png - Precision-recall curves")
    print("   • test_metrics_comparison.png - Performance metrics comparison")
    
    print("\n📁 Generated Reports:")
    print("   • test_results.csv - Performance metrics for all models")
    print("   • test_classification_report.csv - Detailed classification report")
    print("   • evaluation_predictions.csv - Predictions on evaluation set")
    
    if 'df_test_original' in locals():
        print("   • test_set_predictions.csv - Predictions on original test set")
else:
    print("\n📁 Generated Files:")
    print("   • evaluation_predictions.csv - Predictions from all models")

print("\n" + "=" * 80)
