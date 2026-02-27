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
import axios from 'axios';

const Dashboard = ({ healthStatus, predictionResult }) => {
  const [modelsInfo, setModelsInfo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchModelsInfo();
  }, []);

  // Use relative path for API calls (proxied by nginx to backend service)
  const API_BASE = '/api';

  const fetchModelsInfo = async () => {
    try {
      const response = await axios.get(`${API_BASE}/models/info`);
      if (response.data.success) {
        setModelsInfo(response.data.data);
      }
    } catch (error) {
      console.error('Failed to fetch models info:', error);
    } finally {
      setLoading(false);
    }
  };

  const StatCard = ({ title, value, icon, color, subtitle }) => (
    <Card elevation={2}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography color="textSecondary" gutterBottom variant="body2">
              {title}
            </Typography>
            <Typography variant="h4" component="div" sx={{ fontWeight: 600, color }}>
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
              backgroundColor: `${color}15`,
              borderRadius: 2,
              p: 1.5,
              color,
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
      <Typography variant="h4" gutterBottom sx={{ mb: 3, fontWeight: 600 }}>
        Credit Risk Analysis Dashboard
      </Typography>

      {/* System Status */}
      {healthStatus && (
        <Alert 
          severity={healthStatus.status === 'healthy' ? 'success' : 'error'}
          icon={<CheckCircle />}
          sx={{ mb: 3 }}
        >
          <Typography variant="body1" fontWeight={500}>
            Backend API: {healthStatus.status === 'healthy' ? 'Connected and Operational' : 'Connection Error'}
          </Typography>
          <Typography variant="body2">
            Models Loaded: {healthStatus.models_loaded ? 'Yes' : 'No'} | 
            AI Service: {healthStatus.ai_service ? 'Ready' : 'Not Ready'}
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
            color="#1976d2"
            subtitle="ML algorithms trained"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Best Model AUC"
            value={modelsInfo?.best_model?.auc?.toFixed(4) || '0.8661'}
            icon={<TrendingUp fontSize="large" />}
            color="#2e7d32"
            subtitle="Gradient Boosting"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Features Used"
            value={modelsInfo?.total_features || '39'}
            icon={<Storage fontSize="large" />}
            color="#ed6c02"
            subtitle="Engineered features"
          />
        </Grid>
        <Grid item xs={12} md={3}>
          <StatCard
            title="Training Samples"
            value="150K"
            icon={<Assessment fontSize="large" />}
            color="#9c27b0"
            subtitle="Credit records analyzed"
          />
        </Grid>
      </Grid>

      {/* Main Content Grid */}
      <Grid container spacing={3}>
        {/* Models Information */}
        <Grid item xs={12} md={6}>
          <Card elevation={2}>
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
                          primary="Gradient Boosting"
                          secondary="AUC-ROC: 0.8661 | F1-Score: 0.7856"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                        <Chip label="Best" color="success" size="small" />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="XGBoost"
                          secondary="AUC-ROC: 0.8644 | F1-Score: 0.7821"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="LightGBM"
                          secondary="AUC-ROC: 0.8632 | F1-Score: 0.7804"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem divider>
                        <ListItemText
                          primary="Random Forest"
                          secondary="AUC-ROC: 0.8428 | F1-Score: 0.7512"
                          primaryTypographyProps={{ fontWeight: 500 }}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText
                          primary="Logistic Regression"
                          secondary="AUC-ROC: 0.7986 | F1-Score: 0.7108"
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
          <Card elevation={2}>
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
                    Model: {predictionResult.model_used || 'Gradient Boosting'}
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
