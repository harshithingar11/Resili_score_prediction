# Why Recall is Critical for Credit Risk Assessment

## 🎯 The Problem: False Negatives are Costly

In credit risk prediction, we have two types of errors:

### 1. **False Positive (Type I Error)**
- **What:** Predicting someone will default when they won't
- **Impact:** We reject a good customer's loan application
- **Cost:** Lost business opportunity, customer dissatisfaction
- **Severity:** ⚠️ Moderate (missed revenue, but no direct financial loss)

### 2. **False Negative (Type II Error)** ❌ CRITICAL
- **What:** Predicting someone won't default when they actually will
- **Impact:** We approve a loan to someone who will default
- **Cost:** Direct financial loss from unpaid loans, bad debt
- **Severity:** 🚨 **SEVERE** (actual monetary loss)

## 📊 Metric Focus: Recall

### What is Recall?

$$Recall = \frac{True\ Positives}{True\ Positives + False\ Negatives}$$

**In simple terms:** *"Of all the actual defaulters, how many did we catch?"*

### Why Recall Matters Most

- **High Recall (70%+):** We catch most potential defaulters → Minimize financial losses
- **Low Recall (20%):** We miss 80% of defaulters → Massive financial risk!

## 🏆 Our Model Selection

### Current Best Model: **LightGBM**

| Metric | Value | Why It Matters |
|--------|-------|----------------|
| **Recall** | **71.97%** | We catch 72% of all defaulters |
| ROC-AUC | 86.29% | Strong overall discrimination ability |
| F1-Score | 36.35% | Balanced precision-recall trade-off |
| Precision | 24.31% | Some false positives (acceptable trade-off) |

### Model Comparison (Sorted by Recall)

| Model | Recall | ROC-AUC | Defaulters Caught |
|-------|--------|---------|-------------------|
| **🌟 LightGBM** | **71.97%** | 86.29% | **✅ 72 out of 100** |
| XGBoost | 68.98% | 85.99% | 69 out of 100 |
| Logistic Regression | 66.98% | 80.07% | 67 out of 100 |
| Random Forest | 58.75% | 86.46% | 59 out of 100 |
| Gradient Boosting | 19.75% | 86.61% | ❌ Only 20 out of 100 |

**Note:** Gradient Boosting has the highest AUC (86.61%) but **misses 80% of defaulters** - unacceptable for credit risk!

## 💡 Business Impact

### Scenario: 100 Loan Applications, 10 Will Default

**Using Old Model (Gradient Boosting - 20% Recall):**
- Catch: 2 defaulters
- Miss: 8 defaulters → **8 × Loan Amount = Major Loss**
- False Positives: ~5 good customers rejected

**Using New Model (LightGBM - 72% Recall):**
- Catch: 7-8 defaulters
- Miss: 2-3 defaulters → **Much smaller loss**
- False Positives: ~15 good customers rejected

**Result:** We protect significantly more capital, even though we're more conservative.

## 🔧 Implementation Details

### Model Service Update
```python
# backend/model_service.py
# Select best model based on RECALL (not AUC)
best_model_row = df.loc[df['Recall'].idxmax()]
self.best_model_name = best_model_row['Model']  # Returns "LightGBM"
```

### Dashboard Display
- **Primary Metric:** Recall (red bar - highest priority)
- **Secondary Metrics:** AUC, F1-Score
- **Visual Indicator:** LightGBM marked with ⭐ in chart
- **Alert Banner:** Explains Recall priority

## 📈 Threshold Optimization

LightGBM uses an **optimal threshold of 0.47** (instead of default 0.5):

| Threshold | Recall | Precision | F1-Score |
|-----------|--------|-----------|----------|
| Default (0.5) | 71.97% | 24.31% | 36.35% |
| Optimal (0.47) | 74.86% | 23.06% | 35.26% |

**Optimal threshold increases Recall from 72% → 75%** (catches 3 more defaulters per 100).

## 🎓 Key Takeaways

1. **Recall > Precision** for credit risk - Missing a defaulter is worse than rejecting a good customer
2. **LightGBM is our best model** with 72% Recall - not Gradient Boosting despite higher AUC
3. **Lower precision is acceptable** - Being conservative protects capital
4. **Business context matters** - Different ML tasks need different metrics
5. **Always validate metrics** against business goals, not just mathematical optimization

## 📚 Related Documentation

- [Model Training Guide](USAGE_GUIDE.md)
- [Feature Engineering](README.md#features)
- [API Documentation](README.md#api-endpoints)

---

**Last Updated:** February 26, 2026  
**Model Version:** LightGBM v1.0 (Recall-optimized)
