import React from 'react';
import { Box, Container, Typography, Link, Grid, IconButton } from '@mui/material';
import { GitHub, LinkedIn, Email } from '@mui/icons-material';

const Footer = () => {
  return (
    <Box
      component="footer"
      sx={{
        py: 3,
        px: 2,
        mt: 'auto',
        background: 'rgba(255, 255, 255, 0.25)',
        backdropFilter: 'blur(20px)',
        borderTop: '1px solid rgba(255, 255, 255, 0.4)',
      }}
    >
      <Container maxWidth="xl">
        <Grid container spacing={3} alignItems="center">
          <Grid item xs={12} sm={4}>
            <Typography variant="h6" sx={{ fontWeight: 700, color: 'white' }}>
              ResiliScore
            </Typography>
            <Typography variant="body2" sx={{ color: 'rgba(255, 255, 255, 0.8)', mt: 1 }}>
              AI-Powered Credit Risk Analysis
            </Typography>
          </Grid>
          
          <Grid item xs={12} sm={4} textAlign="center">
            <Typography variant="body2" sx={{  color: 'rgba(255, 255, 255, 0.9)', fontWeight: 500 }}>
              © {new Date().getFullYear()} ResiliScore. All rights reserved.
            </Typography>
            <Typography variant="caption" sx={{ color: 'rgba(255, 255, 255, 0.7)' }}>
              Built with React & Flask | Powered by Llama AI
            </Typography>
          </Grid>
          
          <Grid item xs={12} sm={4} sx={{ display: 'flex', justifyContent: 'flex-end' }}>
            <IconButton
              component="a"
              href="https://github.com/harshithingar11/Resili_score_prediction"
              target="_blank"
              sx={{ color: 'white', '&:hover': { transform: 'scale(1.1)' }, transition: 'transform 0.2s' }}
            >
              <GitHub />
            </IconButton>
            <IconButton
              sx={{ color: 'white', '&:hover': { transform: 'scale(1.1)' }, transition: 'transform 0.2s' }}
            >
              <LinkedIn />
            </IconButton>
            <IconButton
              sx={{ color: 'white', '&:hover': { transform: 'scale(1.1)' }, transition: 'transform 0.2s' }}
            >
              <Email />
            </IconButton>
          </Grid>
        </Grid>
      </Container>
    </Box>
  );
};

export default Footer;
