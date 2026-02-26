import React, { useState, useEffect } from 'react';
import {
  Grid,
  Typography,
  Box,
  Card,
  CardContent,
  CardHeader,
  Divider,
  List,
  ListItem,
  ListItemText,
  Chip,
  LinearProgress,
  Alert,
} from '@mui/material';
import {
  TrendingUp,
  Assessment,
  CheckCircle,
  Memory,
  Storage,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
} from 'recharts';
import axios from 'axios';

const Dashboard = ({ healthStatus, predictionResult }) => {
  const [modelsInfo, setModelsInfo] = useState(null);
  const [metricsData, setMetricsData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchModelsInfo();
    fetchMetrics();
  }, []);

  const fetchModelsInfo = async () => {
    try {
      const response = await axios.get('/api/models/info');
      if (response.data.success) {
        setModelsInfo(response.data.data);
      }
    } catch (error) {
      console.error('Failed to fetch models info:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMetrics = async () => {
    try {
      const response = await axios.get('/api/metrics/model');
      if (response.data.success) {
        setMetricsData(response.data.data);
      }
    } catch (error) {
      console.error('Failed to fetch metrics:', error);
    }
  };

  // Transform metrics data for chart
  const getChartData = () => {
    if (!metricsData || !metricsData.metrics) {
      // Fallback data
      return [
        { name: 'LightGBM ⭐', AUC: 0.8629, F1: 0.3635, Recall: 0.7197 },
        { name: 'XGBoost', AUC: 0.8599, F1: 0.3705, Recall: 0.6898 },
        { name: 'Logistic Reg', AUC: 0.8007, F1: 0.2857, Recall: 0.6698 },
        { name: 'Random Forest', AUC: 0.8646, F1: 0.4167, Recall: 0.5875 },
        { name: 'Gradient Boosting', AUC: 0.8661, F1: 0.2938, Recall: 0.1975 },
      ];
    }

    // Sort by Recall (descending)
    const sortedMetrics = [...metricsData.metrics].sort((a, b) => b.Recall - a.Recall);
    
    return sortedMetrics.map((m, index) => {
      // Normalize model names
      let displayName = m.Model;
      if (displayName === 'Lightgbm') displayName = 'LightGBM';
      if (displayName === 'Xgboost') displayName = 'XGBoost';
      
      // Add star to best model (highest Recall)
      if (index === 0) {
        displayName += ' ⭐';
      }
      
      return {
        name: displayName,
        AUC: parseFloat(m['ROC-AUC'].toFixed(4)),
        F1: parseFloat(m['F1-Score'].toFixed(4)),
        Recall: parseFloat(m.Recall.toFixed(4)),
      };
    });
  };

  // Get best recall percentage
  const getBestRecall = () => {
    if (!metricsData || !metricsData.metrics) {
      return '72%'; // Fallback
    }
    const maxRecall = Math.max(...metricsData.metrics.map(m => m.Recall));
    return `${Math.round(maxRecall * 100)}%`;
  };

  // Get best model name
  const getBestModelName = () => {
    if (!metricsData || !metricsData.metrics) {
      return 'LightGBM'; // Fallback
    }
    const sortedMetrics = [...metricsData.metrics].sort((a, b) => b.Recall - a.Recall);
    let modelName = sortedMetrics[0].Model;
    if (modelName === 'Lightgbm') modelName = 'LightGBM';
    if (modelName === 'Xgboost') modelName = 'XGBoost';
    return modelName;
  };

  const StatCard = ({ title, value, icon, color, subtitle }) => (
    <Card 
      elevation={3}
      sx={{
        background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.98) 0%, rgba(255, 255, 255, 0.95) 100%)',
        backdropFilter: 'blur(20px)',
        borderLeft: `6px solid ${color}`,
        border: '1px solid rgba(255, 255, 255, 0.5)',
        transition: 'all 0.3s ease-in-out',
        '&:hover': {
          transform: 'translateY(-8px) scale(1.02)',
          boxShadow: `0 12px 32px ${color}50`,
          borderLeftColor: color,
        },
      }}
    >
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography color="textSecondary" gutterBottom variant="body2" fontWeight={500}>
              {title}
            </Typography>
            <Typography 
              variant="h3" 
              component="div" 
              sx={{ 
                fontWeight: 800, 
                color,
                mb: 1,
                textShadow: `0 2px 4px ${color}20`,
              }}
            >
              {value}
            </Typography>
            {subtitle && (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                {subtitle}
              </Typography>
            )}
          </Box>
          <Box
            sx={{
              background: `linear-gradient(135deg, ${color}25 0%, ${color}10 100%)`,
              borderRadius: 3,
              p: 1.5,
              color,
              boxShadow: `0 4px 12px ${color}30`,
              border: `1px solid ${color}30`,
            }}
          >
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      <Box 
        sx={{ 
          mb: 4,
          p: 3,
          background: 'linear-gradient(135deg, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.7) 100%)',
          borderRadius: 3,
          backdropFilter: 'blur(10px)',
          border: '1px solid rgba(255,255,255,0.3)',
        }}
      >
        <Typography 
          variant="h3" 
          gutterBottom 
          sx={{ 
            fontWeight: 700,
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            mb: 1,
          }}
        >
          Credit Risk Analysis Dashboard
        </Typography>
        <Typography variant="body1" color="textSecondary" sx={{ fontWeight: 500 }}>
          Real-time ML-powered credit risk assessment and monitoring
        </Typography>
      </Box>

      {/* System Status */}
      {healthStatus && (
        <Alert 
          severity={healthStatus.status === 'healthy' ? 'success' : 'error'}
          icon={<CheckCircle />}
          sx={{ 
            mb: 3,
            borderRadius: 2,
            background: healthStatus.status === 'healthy'
              ? 'linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.05) 100%)'
              : 'linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(220, 38, 38, 0.05) 100%)',
            border: healthStatus.status === 'healthy' 
              ? '1px solid rgba(16, 185, 129, 0.3)'
              : '1px solid rgba(239, 68, 68, 0.3)',
          }}
        >
          <Typography variant="body1" fontWeight={600}>
            Backend API: {healthStatus.status === 'healthy' ? 'Connected and Operational' : 'Connection Error'}
          </Typography>
          <Typography variant="body2">
            Models Loaded: {healthStatus.models_loaded ? '✓ Yes' : '✗ No'} | 
            AI Service: {healthStatus.ai_service ? '✓ Ready' : '✗ Not Ready'}
          </Typography>
        </Alert>
      )}

      {/* Stats Grid */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Models Available"
            value={modelsInfo?.total_models || '5'}
            icon={<Memory fontSize="large" />}
            color="#2563eb"
            subtitle="ML algorithms trained"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Best Recall"
            value={getBestRecall()}
            icon={<TrendingUp fontSize="large" />}
            color="#ef4444"
            subtitle={`${getBestModelName()} (catches defaulters)`}
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Features Used"
            value={modelsInfo?.features_count || '39'}
            icon={<Storage fontSize="large" />}
            color="#f59e0b"
            subtitle="Engineered features"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Training Samples"
            value="150K"
            icon={<Assessment fontSize="large" />}
            color="#7c3aed"
            subtitle="Credit records analyzed"
          />
        </Grid>
      </Grid>

      {/* Main Content Grid */}
      <Grid container spacing={3}>
        {/* Model Performance Chart */}
        <Grid item xs={12}>
          <Card 
            elevation={3}
            sx={{
              background: 'rgba(255, 255, 255, 0.98)',
              backdropFilter: 'blur(20px)',
              border: '1px solid rgba(255, 255, 255, 0.5)',
            }}
          >
            <CardHeader
              title="Model Performance Comparison"
              titleTypographyProps={{ variant: 'h6', fontWeight: 600 }}
              subheader="Recall is prioritized to catch all potential defaulters"
              subheaderTypographyProps={{ color: 'error', fontWeight: 500 }}
            />
            <Divider />
            <CardContent>
              <Alert severity="info" sx={{ mb: 2 }}>
                <Typography variant="body2" fontWeight={600}>
                  🎯 Balanced Approach: We use <strong>LightGBM with Youden's threshold (45%)</strong> for optimal balance.
                  High Recall (72%) catches most defaulters while maintaining reasonable precision.
                </Typography>
              </Alert>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart
                  data={getChartData()}
                  margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis domain={[0, 1]} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="Recall" fill="#ef4444" radius={[8, 8, 0, 0]} />
                  <Bar dataKey="AUC" fill="#2563eb" radius={[8, 8, 0, 0]} />
                  <Bar dataKey="F1" fill="#10b981" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        {/* Models Information */}
        <Grid item xs={12} md={6}>
          <Card 
            elevation={3}
            sx={{
              background: 'rgba(255, 255, 255, 0.98)',
              backdropFilter: 'blur(20px)',
              border: '1px solid rgba(255, 255, 255, 0.5)',
              height: '100%',
            }}
          >
            <CardHeader
              title="Available Models"
              titleTypographyProps={{ variant: 'h6', fontWeight: 600 }}
            />
            <Divider />
            <CardContent>
              {loading ? (
                <LinearProgress />
              ) : (
                <List>
                  {modelsInfo?.models?.map((model, index) => (
                    <ListItem key={index} divider={index < modelsInfo.models.length - 1}>
                      <ListItemText
                        primary={model.name}
                        secondary={`AUC-ROC: ${model.auc.toFixed(4)} | F1-Score: ${model.f1.toFixed(4)}`}
                        primaryTypographyProps={{ fontWeight: 500 }}
                      />
                      {model.is_best && (
                        <Chip label="Best" color="success" size="small" />
                      )}
                    </ListItem>
                  )) || (
                    <>
                      <ListItem divider>
                        <ListItemText
                          primary="LightGBM"
                          secondary="Recall: 0.7197 | AUC-ROC: 0.8629 | F1-Score: 0.3635"
                          primaryTypographyProps={{ fontWeight: 600 }}
                        />
                        <Chip label="Best" color="success" size="small" />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="XGBoost"
                          secondary="Recall: 0.6898 | AUC-ROC: 0.8599 | F1-Score: 0.3705"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="Logistic Regression"
                          secondary="Recall: 0.6698 | AUC-ROC: 0.8007 | F1-Score: 0.2857"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="Random Forest"
                          secondary="Recall: 0.5875 | AUC-ROC: 0.8646 | F1-Score: 0.4167"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText
                          primary="Gradient Boosting"
                          secondary="Recall: 0.1975 | AUC-ROC: 0.8661 | F1-Score: 0.2938"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                    </>
                  )}
                </List>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Prediction */}
        <Grid item xs={12} md={6}>
          <Card 
            elevation={3}
            sx={{
              background: 'rgba(255, 255, 255, 0.98)',
              backdropFilter: 'blur(20px)',
              border: '1px solid rgba(255, 255, 255, 0.5)',
              height: '100%',
            }}
          >
            <CardHeader
              title="Recent Prediction"
              titleTypographyProps={{ variant: 'h6', fontWeight: 600 }}
            />
            <Divider />
            <CardContent>
              {predictionResult ? (
                <Box>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                    <Typography variant="body1" fontWeight={500}>
                      Risk Assessment
                    </Typography>
                    <Chip
                      label={predictionResult.prediction === 1 ? 'High Risk' : 'Low Risk'}
                      color={predictionResult.prediction === 1 ? 'error' : 'success'}
                    />
                  </Box>
                  
                  <Box mb={2}>
                    <Typography variant="body2" color="textSecondary" gutterBottom>
                      Default Probability
                    </Typography>
                    <Box display="flex" alignItems="center" gap={2}>
                      <LinearProgress
                        variant="determinate"
                        value={predictionResult.probability * 100}
                        sx={{ flexGrow: 1, height: 8, borderRadius: 1 }}
                        color={predictionResult.probability > 0.5 ? 'error' : 'success'}
                      />
                      <Typography variant="h6" fontWeight={600}>
                        {(predictionResult.probability * 100).toFixed(1)}%
                      </Typography>
                    </Box>
                  </Box>

                  <Divider sx={{ my: 2 }} />

                  <Typography variant="body2" color="textSecondary">
                    Model: {predictionResult.model_used || 'LightGBM'}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    Timestamp: {new Date().toLocaleString()}
                  </Typography>
                </Box>
              ) : (
                <Box textAlign="center" py={4}>
                  <Typography color="textSecondary">
                    No predictions yet. Go to "New Prediction" to analyze credit risk.
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* System Information */}
        <Grid item xs={12}>
          <Card elevation={2}>
            <CardHeader
              title="System Information"
              titleTypographyProps={{ variant: 'h6', fontWeight: 600 }}
            />
            <Divider />
            <CardContent>
              <Grid container spacing={2}>
                <Grid item xs={12} md={4}>
                  <Typography variant="body2" color="textSecondary" gutterBottom>
                    Framework
                  </Typography>
                  <Typography variant="body1" fontWeight={500}>
                    Python 3.11 + Flask + React
                  </Typography>
                </Grid>
                <Grid item xs={12} md={4}>
                  <Typography variant="body2" color="textSecondary" gutterBottom>
                    ML Libraries
                  </Typography>
                  <Typography variant="body1" fontWeight={500}>
                    XGBoost, LightGBM, Scikit-learn
                  </Typography>
                </Grid>
                <Grid item xs={12} md={4}>
                  <Typography variant="body2" color="textSecondary" gutterBottom>
                    Dataset
                  </Typography>
                  <Typography variant="body1" fontWeight={500}>
                    150,000 training samples
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default Dashboard;
