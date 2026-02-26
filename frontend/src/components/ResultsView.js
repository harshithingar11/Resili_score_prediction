import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Chip,
  Divider,
  Button,
  CircularProgress,
  Alert,
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material';
import {
  CheckCircle,
  Warning,
  Error,
  Assessment,
  Download,
  Psychology,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import axios from 'axios';

const ResultsView = ({ predictionResult, showSnackbar }) => {
  const navigate = useNavigate();
  const [generatingReport, setGeneratingReport] = useState(false);
  const [aiReport, setAiReport] = useState(null);

  useEffect(() => {
    // Auto-generate AI report if prediction exists but report doesn't
    if (predictionResult && !aiReport && !generatingReport) {
      generateAIReport();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [predictionResult]);

  const generateAIReport = async () => {
    if (!predictionResult) {
      showSnackbar('No prediction data available', 'warning');
      return;
    }

    setGeneratingReport(true);
    try {
      // Prepare payload with correct structure for backend
      const reportPayload = {
        prediction_result: {
          prediction: predictionResult.prediction,
          probability: predictionResult.probability,
          risk_level: predictionResult.risk_level,
          confidence: predictionResult.confidence,
          model_used: predictionResult.model_used,
          ensemble_predictions: predictionResult.ensemble_predictions || {}
        },
        customer_info: {},
        report_type: 'detailed'
      };
      
      const response = await axios.post('/api/report/generate', reportPayload);

      if (response.data.success) {
        // Extract content from the correct response path
        setAiReport(response.data.data.content);
        showSnackbar('AI report generated successfully!', 'success');
      } else {
        showSnackbar('Failed to generate report: ' + response.data.error, 'error');
      }
    } catch (error) {
      console.error('Report generation error:', error);
      const errorMsg = error.response?.data?.error || error.message;
      showSnackbar('Failed to generate AI report: ' + errorMsg, 'error');
    } finally {
      setGeneratingReport(false);
    }
  };

  if (!predictionResult) {
    return (
      <Box>
        <Alert severity="info" sx={{ mb: 3 }}>
          No prediction results available. Please submit a prediction first.
        </Alert>
        <Button
          variant="contained"
          onClick={() => navigate('/predict')}
        >
          Go to Prediction Form
        </Button>
      </Box>
    );
  }

  const {
    prediction,
    probability,
    risk_level,
    confidence,
    model_used,
  } = predictionResult;

  // Calculate risk score from probability (higher score = lower risk)
  const risk_score = Math.round((1 - probability) * 1000);
  
  // Extract ensemble predictions if available
  const ensemble_predictions = predictionResult.ensemble_predictions || null;

  const getRiskColor = (level) => {
    switch (level.toLowerCase()) {
      case 'very low':
      case 'low':
        return 'success';
      case 'medium':
        return 'warning';
      case 'high':
      case 'very high':
        return 'error';
      default:
        return 'default';
    }
  };

  const getRiskIcon = (level) => {
    const color = getRiskColor(level);
    if (color === 'success') return <CheckCircle />;
    if (color === 'warning') return <Warning />;
    return <Error />;
  };

  return (
    <Box>
      <Typography 
        variant="h4" 
        gutterBottom 
        sx={{ 
          mb: 3, 
          fontWeight: 700,
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
        }}
      >
        Prediction Results
      </Typography>

      {/* Main Prediction Card */}
      <Paper 
        elevation={3} 
        sx={{ 
          p: 4, 
          mb: 3,
          background: 'rgba(255, 255, 255, 0.98)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.5)',
          borderRadius: 2,
        }}
      >
        <Grid container spacing={4}>
          {/* Prediction Status */}
          <Grid item xs={12} md={6}>
            <Box textAlign="center">
              <Box
                sx={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  width: 120,
                  height: 120,
                  borderRadius: '50%',
                  backgroundColor: prediction === 1 ? 'error.light' : 'success.light',
                  mb: 2,
                }}
              >
                {prediction === 1 ? (
                  <Error sx={{ fontSize: 60, color: 'error.dark' }} />
                ) : (
                  <CheckCircle sx={{ fontSize: 60, color: 'success.dark' }} />
                )}
              </Box>
              <Typography variant="h5" fontWeight={600} gutterBottom>
                {prediction === 1 ? 'High Risk of Default' : 'Low Risk of Default'}
              </Typography>
              <Typography variant="body1" color="textSecondary">
                Prediction: {prediction === 1 ? 'Default' : 'No Default'}
              </Typography>
            </Box>
          </Grid>

          {/* Risk Metrics */}
          <Grid item xs={12} md={6}>
            <Card variant="outlined" sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  Risk Assessment
                </Typography>
                <Divider sx={{ mb: 2 }} />
                
                <Box mb={2}>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">Default Probability</Typography>
                    <Typography variant="body2" fontWeight={600}>
                      {(probability * 100).toFixed(2)}%
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={probability * 100}
                    color={probability > 0.5 ? 'error' : 'success'}
                    sx={{ height: 8, borderRadius: 1 }}
                  />
                </Box>

                <Box mb={2}>
                  <Box display="flex" justifyContent="space-between" mb={1}>
                    <Typography variant="body2">ResiliScore</Typography>
                    <Typography variant="body2" fontWeight={600}>
                      {risk_score.toFixed(0)} / 1000
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={(risk_score / 1000) * 100}
                    color={risk_score > 700 ? 'success' : risk_score > 400 ? 'warning' : 'error'}
                    sx={{ height: 8, borderRadius: 1 }}
                  />
                </Box>

                <Box display="flex" alignItems="center" justifyContent="space-between">
                  <Typography variant="body2">Risk Level:</Typography>
                  <Chip
                    icon={getRiskIcon(risk_level)}
                    label={risk_level}
                    color={getRiskColor(risk_level)}
                    sx={{ fontWeight: 600 }}
                  />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Ensemble Model Predictions */}
      {ensemble_predictions && Object.keys(ensemble_predictions).length > 0 && (
        <Paper 
          elevation={3} 
          sx={{ 
            p: 3, 
            mb: 3,
            background: 'rgba(255, 255, 255, 0.98)',
            backdropFilter: 'blur(20px)',
            border: '1px solid rgba(255, 255, 255, 0.5)',
            borderRadius: 2,
          }}
        >
          <Typography variant="h6" gutterBottom fontWeight={600}>
            <Assessment sx={{ mr: 1, verticalAlign: 'middle' }} />
            Ensemble Model Analysis
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell><strong>Model</strong></TableCell>
                  <TableCell align="center"><strong>Prediction</strong></TableCell>
                  <TableCell align="right"><strong>Probability</strong></TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {Object.entries(ensemble_predictions).map(([model, data]) => (
                  <TableRow key={model}>
                    <TableCell>{model}</TableCell>
                    <TableCell align="center">
                      <Chip
                        size="small"
                        label={data.prediction === 1 ? 'Default' : 'No Default'}
                        color={data.prediction === 1 ? 'error' : 'success'}
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell align="right">
                      {(data.probability * 100).toFixed(2)}%
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Paper>
      )}

      {/* AI-Generated Report */}
      <Paper 
        elevation={3} 
        sx={{ 
          p: 3, 
          mb: 3,
          background: 'rgba(255, 255, 255, 0.98)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.5)',
          borderRadius: 2,
        }}
      >
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h6" fontWeight={600}>
            <Psychology sx={{ mr: 1, verticalAlign: 'middle' }} />
            AI-Generated Risk Analysis Report
          </Typography>
          <Button
            variant="outlined"
            size="small"
            startIcon={generatingReport ? <CircularProgress size={16} /> : <Psychology />}
            onClick={generateAIReport}
            disabled={generatingReport}
          >
            {generatingReport ? 'Generating...' : 'Regenerate Report'}
          </Button>
        </Box>
        <Divider sx={{ mb: 2 }} />

        {generatingReport ? (
          <Box display="flex" flexDirection="column" alignItems="center" py={4}>
            <CircularProgress sx={{ mb: 2 }} />
            <Typography color="textSecondary">
              Generating comprehensive AI analysis...
            </Typography>
          </Box>
        ) : aiReport ? (
          <Box
            sx={{
              '& h1, & h2, & h3': { fontWeight: 600, mt: 2, mb: 1 },
              '& p': { mb: 1.5 },
              '& ul, & ol': { pl: 3 },
              '& li': { mb: 0.5 },
              '& code': {
                backgroundColor: '#f5f5f5',
                padding: '2px 6px',
                borderRadius: 1,
                fontFamily: 'monospace',
              },
            }}
          >
            <ReactMarkdown>{aiReport}</ReactMarkdown>
          </Box>
        ) : (
          <Alert severity="info">
            Click "Generate Report" to create a comprehensive AI-powered risk analysis.
          </Alert>
        )}
      </Paper>

      {/* Actions */}
      <Box display="flex" justifyContent="space-between">
        <Button
          variant="outlined"
          onClick={() => navigate('/predict')}
        >
          New Prediction
        </Button>
        <Box>
          <Button
            variant="outlined"
            startIcon={<Download />}
            sx={{ mr: 2 }}
            onClick={() => {
              // Download results as JSON
              const dataStr = JSON.stringify(predictionResult, null, 2);
              const dataBlob = new Blob([dataStr], { type: 'application/json' });
              const url = URL.createObjectURL(dataBlob);
              const link = document.createElement('a');
              link.href = url;
              link.download = 'prediction_results.json';
              link.click();
              showSnackbar('Results downloaded!', 'success');
            }}
          >
            Download JSON
          </Button>
          <Button
            variant="contained"
            startIcon={<Assessment />}
            onClick={() => navigate('/visualizations')}
          >
            View All Visualizations
          </Button>
        </Box>
      </Box>
    </Box>
  );
};

export default ResultsView;
