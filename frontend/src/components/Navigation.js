import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  Chip,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  Assessment as AssessmentIcon,
  BarChart as BarChartIcon,
  PriorityHigh as PriorityHighIcon,
  CheckCircle as CheckCircleIcon,
} from '@mui/icons-material';

const Navigation = ({ healthStatus }) => {
  const location = useLocation();

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: <DashboardIcon /> },
    { path: '/predict', label: 'New Prediction', icon: <AssessmentIcon /> },
    { path: '/visualizations', label: 'Visualizations', icon: <BarChartIcon /> },
  ];

  return (
    <AppBar 
      position="static" 
      elevation={0}
      sx={{
        background: 'rgba(255, 255, 255, 0.25)',
        backdropFilter: 'blur(20px)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.4)',
        boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.15)',
      }}
    >
      <Toolbar sx={{ py: 1 }}>
        <Box 
          sx={{ 
            display: 'flex', 
            alignItems: 'center',
            mr: 4,
          }}
        >
          <Box
            sx={{
              width: 40,
              height: 40,
              borderRadius: 2,
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              mr: 1.5,
              boxShadow: '0 4px 12px rgba(102, 126, 234, 0.4)',
            }}
          >
            <AssessmentIcon sx={{ color: 'white', fontSize: 24 }} />
          </Box>
          <Typography 
            variant="h5" 
            component="div" 
            sx={{ 
              fontWeight: 800,
              background: 'linear-gradient(135deg, #FFF 0%, #F0F0F0 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              letterSpacing: '-0.02em',
            }}
          >
            ResiliScore
          </Typography>
        </Box>

        <Box sx={{ flexGrow: 1, display: 'flex', gap: 1 }}>
          {navItems.map((item) => (
            <Button
              key={item.path}
              component={Link}
              to={item.path}
              color="inherit"
              startIcon={item.icon}
              sx={{
                px: 2.5,
                py: 1,
                borderRadius: 2,
                backgroundColor: location.pathname === item.path 
                  ? 'rgba(255, 255, 255, 0.25)' 
                  : 'transparent',
                backdropFilter: location.pathname === item.path ? 'blur(10px)' : 'none',
                border: location.pathname === item.path 
                  ? '1px solid rgba(255, 255, 255, 0.3)' 
                  : '1px solid transparent',
                '&:hover': {
                  backgroundColor: 'rgba(255, 255, 255, 0.2)',
                  backdropFilter: 'blur(10px)',
                  border: '1px solid rgba(255, 255, 255, 0.3)',
                  transform: 'translateY(-2px)',
                },
                transition: 'all 0.3s ease',
                fontWeight: location.pathname === item.path ? 600 : 500,
              }}
            >
              {item.label}
           </Button>
          ))}
        </Box>

        {healthStatus && (
          <Chip
            icon={healthStatus.status === 'healthy' ? <CheckCircleIcon /> : <PriorityHighIcon />}
            label={healthStatus.status === 'healthy' ? 'System Healthy' : 'System Error'}
            color={healthStatus.status === 'healthy' ? 'success' : 'error'}
            size="small"
            sx={{ 
              ml: 2,
              fontWeight: 600,
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
            }}
          />
        )}
      </Toolbar>
    </AppBar>
  );
};

export default Navigation;
