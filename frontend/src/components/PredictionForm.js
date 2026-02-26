import React, { useState } from 'react';
import {
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  Box,
  Card,
  CardContent,
  Divider,
  CircularProgress,
  Tooltip,
  IconButton,
} from '@mui/material';
import {
  Send,
  Refresh,
  Info,
  Person,
  AttachMoney,
  CreditCard,
  TrendingUp,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const PredictionForm = ({ onPrediction, showSnackbar }) => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    // Demographics
    age: 45,
    NumberOfDependents: 2,
    
    // Income & Employment
    MonthlyIncome: 6500,
    
    // Credit Utilization
    RevolvingUtilizationOfUnsecuredLines: 0.35,
    DebtRatio: 0.4,
    
    // Delinquency History
    NumberOfTimes90DaysLate: 0,
    'NumberOfTime60-89DaysPastDueNotWorse': 0,
    'NumberOfTime30-59DaysPastDueNotWorse': 1,
    
    // Credit Lines
    NumberOfOpenCreditLinesAndLoans: 8,
    NumberRealEstateLoansOrLines: 1,
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: name === 'NumberOfDependents' || 
              name === 'NumberOfTimes90DaysLate' ||
              name === 'NumberOfTime60-89DaysPastDueNotWorse' ||
              name === 'NumberOfTime30-59DaysPastDueNotWorse' ||
              name === 'NumberOfOpenCreditLinesAndLoans' ||
              name === 'NumberRealEstateLoansOrLines' 
              ? parseInt(value) : parseFloat(value),
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    console.log('Form submitted with data:', formData);

    try {
      // Backend expects data wrapped in a "data" field
      const requestPayload = {
        data: formData,
        model: 'LightGBM',  // Using LightGBM (best Recall: 72%)
        include_probability: true,
        include_explanation: false
      };

      console.log('Sending request payload:', requestPayload);

      const response = await axios.post('/api/predict', requestPayload);
      
      console.log('Response received:', response.data);
      
      if (response.data.success) {
        onPrediction(response.data.data);
        showSnackbar('Prediction completed successfully!', 'success');
        navigate('/results');
      } else {
        showSnackbar('Prediction failed: ' + response.data.error, 'error');
      }
    } catch (error) {
      console.error('Prediction error:', error);
      const errorMsg = error.response?.data?.error || error.message;
      showSnackbar('Failed to get prediction: ' + errorMsg, 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFormData({
      age: 45,
      NumberOfDependents: 2,
      MonthlyIncome: 6500,
      RevolvingUtilizationOfUnsecuredLines: 0.35,
      DebtRatio: 0.4,
      NumberOfTimes90DaysLate: 0,
      'NumberOfTime60-89DaysPastDueNotWorse': 0,
      'NumberOfTime30-59DaysPastDueNotWorse': 1,
      NumberOfOpenCreditLinesAndLoans: 8,
      NumberRealEstateLoansOrLines: 1,
    });
    showSnackbar('Form reset to default values', 'info');
  };

  const FieldTooltip = ({ text }) => (
    <Tooltip title={text} arrow placement="right">
      <IconButton size="small" sx={{ ml: 1 }}>
        <Info fontSize="small" />
      </IconButton>
    </Tooltip>
  );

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
        Credit Risk Prediction
      </Typography>

      <Paper 
        elevation={3} 
        sx={{ 
          p: 4,
          background: 'rgba(255, 255, 255, 0.98)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.5)',
          borderRadius: 2,
        }}
      >
        <form onSubmit={handleSubmit}>
          <Grid container spacing={3}>
            {/* Demographics Section */}
            <Grid item xs={12}>
              <Card 
                variant="outlined" 
                sx={{ 
                  background: 'linear-gradient(135deg, #2563eb08 0%, #2563eb02 100%)',
                  borderLeft: '4px solid #2563eb',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 12px rgba(37, 99, 235, 0.15)',
                  },
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" mb={2}>
                    <Person sx={{ mr: 1, color: 'primary.main' }} />
                    <Typography variant="h6" fontWeight={600}>
                      Demographics
                    </Typography>
                  </Box>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Age"
                        name="age"
                        type="number"
                        value={formData.age}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Applicant's age in years" />,
                        }}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Number of Dependents"
                        name="NumberOfDependents"
                        type="number"
                        value={formData.NumberOfDependents}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Number of family dependents (excluding self)" />,
                        }}
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>

            {/* Income & Employment Section */}
            <Grid item xs={12}>
              <Card 
                variant="outlined" 
                sx={{ 
                  background: 'linear-gradient(135deg, #10b98108 0%, #10b98102 100%)',
                  borderLeft: '4px solid #10b981',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 12px rgba(16, 185, 129, 0.15)',
                  },
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" mb={2}>
                    <AttachMoney sx={{ mr: 1, color: 'success.main' }} />
                    <Typography variant="h6" fontWeight={600}>
                      Income & Financial Status
                    </Typography>
                  </Box>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Monthly Income"
                        name="MonthlyIncome"
                        type="number"
                        value={formData.MonthlyIncome}
                        onChange={handleChange}
                        required
                        InputProps={{
                          startAdornment: <Typography sx={{ mr: 1 }}>$</Typography>,
                          endAdornment: <FieldTooltip text="Average monthly income" />,
                        }}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Debt Ratio"
                        name="DebtRatio"
                        type="number"
                        step="0.01"
                        value={formData.DebtRatio}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Total debt payments / Monthly income" />,
                        }}
                        helperText="Monthly debt payments divided by monthly income"
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>

            {/* Credit Utilization Section */}
            <Grid item xs={12}>
              <Card 
                variant="outlined" 
                sx={{ 
                  background: 'linear-gradient(135deg, #f59e0b08 0%, #f59e0b02 100%)',
                  borderLeft: '4px solid #f59e0b',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 12px rgba(245, 158, 11, 0.15)',
                  },
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" mb={2}>
                    <CreditCard sx={{ mr: 1, color: 'warning.main' }} />
                    <Typography variant="h6" fontWeight={600}>
                      Credit Utilization
                    </Typography>
                  </Box>
                  <Grid container spacing={2}>
                    <Grid item xs={12}>
                      <TextField
                        fullWidth
                        label="Revolving Utilization of Unsecured Lines"
                        name="RevolvingUtilizationOfUnsecuredLines"
                        type="number"
                        step="0.01"
                        value={formData.RevolvingUtilizationOfUnsecuredLines}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Total balance / Total credit limit on credit cards" />,
                        }}
                        helperText="Ratio of credit card balance to credit limit (0.35 = 35%)"
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>

            {/* Delinquency History Section */}
            <Grid item xs={12}>
              <Card 
                variant="outlined" 
                sx={{ 
                  background: 'linear-gradient(135deg, #ef444408 0%, #ef444402 100%)',
                  borderLeft: '4px solid #ef4444',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 12px rgba(239, 68, 68, 0.15)',
                  },
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" mb={2}>
                    <TrendingUp sx={{ mr: 1, color: 'error.main' }} />
                    <Typography variant="h6" fontWeight={600}>
                      Delinquency History
                    </Typography>
                  </Box>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={4}>
                      <TextField
                        fullWidth
                        label="30-59 Days Past Due"
                        name="NumberOfTime30-59DaysPastDueNotWorse"
                        type="number"
                        value={formData['NumberOfTime30-59DaysPastDueNotWorse']}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Number of times 30-59 days late in last 2 years" />,
                        }}
                      />
                    </Grid>
                    <Grid item xs={12} md={4}>
                      <TextField
                        fullWidth
                        label="60-89 Days Past Due"
                        name="NumberOfTime60-89DaysPastDueNotWorse"
                        type="number"
                        value={formData['NumberOfTime60-89DaysPastDueNotWorse']}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Number of times 60-89 days late in last 2 years" />,
                        }}
                      />
                    </Grid>
                    <Grid item xs={12} md={4}>
                      <TextField
                        fullWidth
                        label="90+ Days Past Due"
                        name="NumberOfTimes90DaysLate"
                        type="number"
                        value={formData.NumberOfTimes90DaysLate}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Number of times 90+ days late in last 2 years" />,
                        }}
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>

            {/* Credit Lines Section */}
            <Grid item xs={12}>
              <Card 
                variant="outlined" 
                sx={{ 
                  background: 'linear-gradient(135deg, #7c3aed08 0%, #7c3aed02 100%)',
                  borderLeft: '4px solid #7c3aed',
                  transition: 'all 0.3s ease',
                  '&:hover': {
                    transform: 'translateY(-4px)',
                    boxShadow: '0 4px 12px rgba(124, 58, 237, 0.15)',
                  },
                }}
              >
                <CardContent>
                  <Box display="flex" alignItems="center" mb={2}>
                    <CreditCard sx={{ mr: 1, color: 'primary.main' }} />
                    <Typography variant="h6" fontWeight={600}>
                      Credit Lines & Loans
                    </Typography>
                  </Box>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Open Credit Lines & Loans"
                        name="NumberOfOpenCreditLinesAndLoans"
                        type="number"
                        value={formData.NumberOfOpenCreditLinesAndLoans}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Total number of open credit lines and loans" />,
                        }}
                      />
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <TextField
                        fullWidth
                        label="Real Estate Loans or Lines"
                        name="NumberRealEstateLoansOrLines"
                        type="number"
                        value={formData.NumberRealEstateLoansOrLines}
                        onChange={handleChange}
                        required
                        InputProps={{
                          endAdornment: <FieldTooltip text="Number of mortgage and home equity lines" />,
                        }}
                      />
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Divider sx={{ my: 3 }} />

          {/* Action Buttons */}
          <Box display="flex" justifyContent="space-between" alignItems="center">
            <Button
              variant="outlined"
              color="secondary"
              startIcon={<Refresh />}
              onClick={handleReset}
              disabled={loading}
            >
              Reset to Default
            </Button>
            
            <Button
              type="submit"
              variant="contained"
              size="large"
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <Send />}
              disabled={loading}
              sx={{ px: 4 }}
            >
              {loading ? 'Analyzing...' : 'Get Prediction'}
            </Button>
          </Box>
        </form>
      </Paper>
    </Box>
  );
};

export default PredictionForm;
