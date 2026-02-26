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
    <AppBar position="static" elevation={2}>
      <Toolbar>
        <Typography variant="h6" component="div" sx={{ flexGrow: 0, mr: 4, fontWeight: 700 }}>
          ResiliScore
        </Typography>

        <Box sx={{ flexGrow: 1, display: 'flex', gap: 1 }}>
          {navItems.map((item) => (
            <Button
              key={item.path}
              component={Link}
              to={item.path}
              color="inherit"
              startIcon={item.icon}
              sx={{
                backgroundColor: location.pathname === item.path ? 'rgba(255, 255, 255, 0.15)' : 'transparent',
                '&:hover': {
                  backgroundColor: 'rgba(255, 255, 255, 0.25)',
                },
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
            sx={{ ml: 2 }}
          />
        )}
      </Toolbar>
    </AppBar>
  );
};

export default Navigation;
