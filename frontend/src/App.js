import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Container, Box, Alert, Snackbar } from '@mui/material';
import Dashboard from './components/Dashboard';
import PredictionForm from './components/PredictionForm';
import ResultsView from './components/ResultsView';
import VisualizationDisplay from './components/VisualizationDisplay';
import Navigation from './components/Navigation';
import axios from 'axios';

// Theme configuration
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
      dark: '#115293',
      light: '#4791db',
    },
    secondary: {
      main: '#dc004e',
    },
    success: {
      main: '#2e7d32',
    },
    warning: {
      main: '#ed6c02',
    },
    error: {
      main: '#d32f2f',
    },
    background: {
      default: '#f5f5f5',
      paper: '#ffffff',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h3: {
      fontWeight: 600,
    },
    h4: {
      fontWeight: 600,
    },
    h5: {
      fontWeight: 500,
    },
  },
  shape: {
    borderRadius: 8,
  },
});

function App() {
  const [healthStatus, setHealthStatus] = useState(null);
  const [predictionResult, setPredictionResult] = useState(null);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' });

  // Check backend health on mount
  useEffect(() => {
    checkHealth();
  }, []);

  // Use relative path for API calls (proxied by nginx to backend service)
  const API_BASE = '/api';

  const checkHealth = async () => {
    try {
      const response = await axios.get(`${API_BASE}/health`);
      setHealthStatus(response.data);
    } catch (error) {
      console.error('Health check failed:', error);
      setHealthStatus({ status: 'unhealthy', error: error.message });
    }
  };

  const showSnackbar = (message, severity = 'info') => {
    setSnackbar({ open: true, message, severity });
  };

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  const handlePrediction = (result) => {
    setPredictionResult(result);
    showSnackbar('Prediction completed successfully!', 'success');
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
          <Navigation healthStatus={healthStatus} />
          
          <Container maxWidth="xl" sx={{ mt: 4, mb: 4, flex: 1 }}>
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route 
                path="/dashboard" 
                element={
                  <Dashboard 
                    healthStatus={healthStatus} 
                    predictionResult={predictionResult}
                  />
                } 
              />
              <Route 
                path="/predict" 
                element={
                  <PredictionForm 
                    onPrediction={handlePrediction}
                    showSnackbar={showSnackbar}
                  />
                } 
              />
              <Route 
                path="/results" 
                element={
                  <ResultsView 
                    predictionResult={predictionResult}
                    showSnackbar={showSnackbar}
                  />
                } 
              />
              <Route 
                path="/visualizations" 
                element={<VisualizationDisplay />} 
              />
            </Routes>
          </Container>

          <Snackbar 
            open={snackbar.open} 
            autoHideDuration={6000} 
            onClose={handleCloseSnackbar}
            anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
          >
            <Alert 
              onClose={handleCloseSnackbar} 
              severity={snackbar.severity}
              variant="filled"
              sx={{ width: '100%' }}
            >
              {snackbar.message}
            </Alert>
          </Snackbar>
        </Box>
      </Router>
    </ThemeProvider>
  );
}

export default App;
