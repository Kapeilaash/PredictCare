import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  TrendingUp,
  Warning,
  CheckCircle,
  Assessment,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import ApiService from '../../services/api';
import { DashboardData } from '../../types';
import LoadingSpinner from '../../components/common/LoadingSpinner';

const DashboardPage: React.FC = () => {
  const {
    data: dashboardData,
    isLoading,
    isError,
    error,
  } = useQuery<DashboardData>(
    'dashboard-overview',
    () => ApiService.getDashboardOverview(30),
    {
      refetchInterval: 5 * 60 * 1000, // Refetch every 5 minutes
    }
  );

  if (isLoading) {
    return <LoadingSpinner message="Loading your dashboard..." />;
  }

  if (isError) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Alert severity="error">
          Failed to load dashboard data. {(error as any)?.message || 'Please try again later.'}
        </Alert>
      </Container>
    );
  }

  const stats = dashboardData?.stats || {
    total_predictions: 0,
    high_risk_predictions: 0,
    recent_predictions: 0,
    health_score: 0,
  };

  const StatCard: React.FC<{
    title: string;
    value: number;
    icon: React.ReactNode;
    color: string;
    subtitle?: string;
  }> = ({ title, value, icon, color, subtitle }) => (
    <Card>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between">
          <Box>
            <Typography color="textSecondary" gutterBottom variant="h6">
              {title}
            </Typography>
            <Typography variant="h4" component="div" sx={{ color }}>
              {value}
            </Typography>
            {subtitle && (
              <Typography variant="body2" color="textSecondary">
                {subtitle}
              </Typography>
            )}
          </Box>
          <Box sx={{ color }}>{icon}</Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Health Dashboard
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Overview of your health metrics and recent predictions
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Predictions"
            value={stats.total_predictions}
            icon={<Assessment sx={{ fontSize: 40 }} />}
            color="#1976d2"
            subtitle="All time"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="High Risk Alerts"
            value={stats.high_risk_predictions}
            icon={<Warning sx={{ fontSize: 40 }} />}
            color="#f57c00"
            subtitle="Requires attention"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Recent Predictions"
            value={stats.recent_predictions}
            icon={<TrendingUp sx={{ fontSize: 40 }} />}
            color="#388e3c"
            subtitle="Last 30 days"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Health Score"
            value={stats.health_score}
            icon={<CheckCircle sx={{ fontSize: 40 }} />}
            color="#7b1fa2"
            subtitle="Out of 100"
          />
        </Grid>
      </Grid>

      {dashboardData?.health_insights && dashboardData.health_insights.length > 0 && (
        <Card sx={{ mb: 4 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Health Insights
            </Typography>
            {dashboardData.health_insights.map((insight, index) => (
              <Alert
                key={index}
                severity="info"
                sx={{ mb: 1 }}
                icon={<Assessment />}
              >
                {insight}
              </Alert>
            ))}
          </CardContent>
        </Card>
      )}

      {dashboardData?.recent_predictions && dashboardData.recent_predictions.length > 0 && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Recent Predictions
            </Typography>
            <Box>
              {dashboardData.recent_predictions.slice(0, 5).map((prediction: any, index) => (
                <Box
                  key={prediction.id || index}
                  sx={{
                    p: 2,
                    mb: 1,
                    border: '1px solid',
                    borderColor: 'divider',
                    borderRadius: 1,
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                  }}
                >
                  <Box>
                    <Typography variant="subtitle2">
                      {prediction.prediction_type?.replace('_', ' ').toUpperCase() || 'Health Prediction'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {prediction.created_at ? new Date(prediction.created_at).toLocaleDateString() : 'Recent'}
                    </Typography>
                  </Box>
                  <Box
                    className={`risk-indicator risk-${prediction.risk_level || 'moderate'}`}
                  >
                    {prediction.risk_level || 'Moderate'} Risk
                  </Box>
                </Box>
              ))}
            </Box>
          </CardContent>
        </Card>
      )}

      {(!dashboardData?.recent_predictions || dashboardData.recent_predictions.length === 0) && (
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Welcome to Your Health Dashboard
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Start by making your first health prediction to see personalized insights and recommendations.
            </Typography>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default DashboardPage;
