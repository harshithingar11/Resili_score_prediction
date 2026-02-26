import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  CardMedia,
  Tabs,
  Tab,
  Alert,
  CircularProgress,
  Chip,
} from '@mui/material';
import {
  BarChart as BarChartIcon,
  ShowChart,
  Assessment,
} from '@mui/icons-material';
import axios from 'axios';

const VisualizationDisplay = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [visualizations, setVisualizations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchVisualizations();
  }, []);

  const fetchVisualizations = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.get('/api/visualizations/list');
      
      if (response.data.success) {
        const vizList = response.data.data || [];
        setVisualizations(vizList);
      } else {
        setError('Failed to load visualizations');
      }
    } catch (err) {
      console.error('Visualization fetch error:', err);
      setError('Unable to fetch visualizations from server');
    } finally {
      setLoading(false);
    }
  };

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  // Group visualizations by category
  const groupedViz = {
    performance: visualizations.filter(v => 
      v.name.includes('ROC') || 
      v.name.includes('Precision-Recall') ||
      v.name.includes('metrics')
    ),
    confusion: visualizations.filter(v => 
      v.name.includes('confusion') || 
      v.name.includes('Confusion')
    ),
    analysis: visualizations.filter(v => 
      !v.name.includes('ROC') && 
      !v.name.includes('confusion') &&
      !v.name.includes('Precision-Recall') &&
      !v.name.includes('metrics')
    ),
  };

  const ImageCard = ({ viz }) => (
    <Card elevation={2} sx={{ height: '100%' }}>
      <CardMedia
        component="img"
        image={`/api/visualizations/${viz.filename}`}
        alt={viz.name}
        sx={{ 
          height: 400, 
          objectFit: 'contain',
          backgroundColor: '#f5f5f5',
          cursor: 'pointer',
          '&:hover': {
            opacity: 0.9,
          }
        }}
        onClick={() => window.open(`/api/visualizations/${viz.filename}`, '_blank')}
      />
      <CardContent>
        <Typography variant="h6" gutterBottom fontWeight={600}>
          {viz.name}
        </Typography>
        <Typography variant="body2" color="textSecondary">
          {viz.description}
        </Typography>
        <Box mt={1}>
          <Chip 
            label={viz.category} 
            size="small" 
            color="primary" 
            variant="outlined"
          />
        </Box>
      </CardContent>
    </Card>
  );

  if (loading) {
    return (
      <Box display="flex" flexDirection="column" alignItems="center" justifyContent="center" minHeight="60vh">
        <CircularProgress size={60} sx={{ mb: 2 }} />
        <Typography variant="h6" color="textSecondary">
          Loading visualizations...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box>
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
        <Typography variant="body1">
          Make sure the backend server is running and visualizations have been generated.
        </Typography>
      </Box>
    );
  }

  if (visualizations.length === 0) {
    return (
      <Box>
        <Alert severity="info" sx={{ mb: 3 }}>
          No visualizations available yet.
        </Alert>
        <Typography variant="body1">
          Run the model testing script to generate visualizations:
        </Typography>
        <Paper sx={{ p: 2, mt: 2, backgroundColor: '#f5f5f5' }}>
          <code>python test_model.py</code>
        </Paper>
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ mb: 3, fontWeight: 600 }}>
        Model Visualizations
      </Typography>

      <Paper elevation={3} sx={{ mb: 3 }}>
        <Tabs 
          value={activeTab} 
          onChange={handleTabChange}
          variant="fullWidth"
          sx={{ borderBottom: 1, borderColor: 'divider' }}
        >
          <Tab 
            icon={<ShowChart />} 
            label="Performance Metrics" 
            iconPosition="start"
          />
          <Tab 
            icon={<BarChartIcon />} 
            label="Confusion Matrices" 
            iconPosition="start"
          />
          <Tab 
            icon={<Assessment />} 
            label="All Visualizations" 
            iconPosition="start"
          />
        </Tabs>
      </Paper>

      {/* Tab Panels */}
      {activeTab === 0 && (
        <Box>
          <Typography variant="h6" gutterBottom fontWeight={600} sx={{ mb: 2 }}>
            Model Performance Analysis
          </Typography>
          {groupedViz.performance.length > 0 ? (
            <Grid container spacing={3}>
              {groupedViz.performance.map((viz, index) => (
                <Grid item xs={12} md={6} key={index}>
                  <ImageCard viz={viz} />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Alert severity="info">
              No performance visualizations available.
            </Alert>
          )}
        </Box>
      )}

      {activeTab === 1 && (
        <Box>
          <Typography variant="h6" gutterBottom fontWeight={600} sx={{ mb: 2 }}>
            Confusion Matrix Analysis
          </Typography>
          {groupedViz.confusion.length > 0 ? (
            <Grid container spacing={3}>
              {groupedViz.confusion.map((viz, index) => (
                <Grid item xs={12} md={6} key={index}>
                  <ImageCard viz={viz} />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Alert severity="info">
              No confusion matrix visualizations available.
            </Alert>
          )}
        </Box>
      )}

      {activeTab === 2 && (
        <Box>
          <Typography variant="h6" gutterBottom fontWeight={600} sx={{ mb: 2 }}>
            All Visualizations ({visualizations.length})
          </Typography>
          <Grid container spacing={3}>
            {visualizations.map((viz, index) => (
              <Grid item xs={12} md={6} key={index}>
                <ImageCard viz={viz} />
              </Grid>
            ))}
          </Grid>
        </Box>
      )}
    </Box>
  );
};

export default VisualizationDisplay;
