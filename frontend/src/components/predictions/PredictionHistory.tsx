import React from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  Alert,
} from '@mui/material';
import {
  Favorite,
  Bloodtype,
  AccessTime,
  TrendingUp,
} from '@mui/icons-material';
import { PredictionResult } from '../../types';

interface PredictionHistoryProps {
  predictions: PredictionResult[];
}

const PredictionHistory: React.FC<PredictionHistoryProps> = ({ predictions }) => {
  if (!predictions || predictions.length === 0) {
    return (
      <Alert severity="info">
        <Typography variant="body1">
          No prediction history available. Make your first prediction to see results here.
        </Typography>
      </Alert>
    );
  }

  const getPredictionIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case 'heart_disease':
      case 'heart-disease':
        return <Favorite color="error" />;
      case 'diabetes':
        return <Bloodtype color="primary" />;
      default:
        return <TrendingUp />;
    }
  };

  const formatPredictionType = (type: string) => {
    return type.replace(/[_-]/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel.toLowerCase()) {
      case 'low':
        return 'success';
      case 'moderate':
        return 'warning';
      case 'high':
        return 'error';
      case 'critical':
        return 'error';
      default:
        return 'default';
    }
  };

  return (
    <Box>
      {predictions.length > 0 ? (
        <Grid container spacing={2}>
          {predictions.map((prediction, index) => (
            <Grid item xs={12} key={prediction.id || index}>
              <Card variant="outlined">
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between" mb={2}>
                    <Box display="flex" alignItems="center" gap={1}>
                      {getPredictionIcon(prediction.prediction_type)}
                      <Typography variant="h6">
                        {formatPredictionType(prediction.prediction_type)}
                      </Typography>
                    </Box>
                    <Box display="flex" alignItems="center" gap={1}>
                      <AccessTime fontSize="small" color="action" />
                      <Typography variant="body2" color="text.secondary">
                        {prediction.created_at ? 
                          new Date(prediction.created_at).toLocaleDateString('en-US', {
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit'
                          }) : 
                          'Unknown date'
                        }
                      </Typography>
                    </Box>
                  </Box>

                  <Grid container spacing={2} alignItems="center">
                    <Grid item xs={12} sm={3}>
                      <Box textAlign="center">
                        <Typography variant="body2" color="text.secondary">
                          Risk Level
                        </Typography>
                        <Chip
                          label={prediction.risk_level.toUpperCase()}
                          color={getRiskColor(prediction.risk_level) as any}
                          variant="filled"
                        />
                      </Box>
                    </Grid>
                    <Grid item xs={12} sm={3}>
                      <Box textAlign="center">
                        <Typography variant="body2" color="text.secondary">
                          Confidence
                        </Typography>
                        <Typography variant="h6">
                          {(prediction.confidence_score * 100).toFixed(1)}%
                        </Typography>
                      </Box>
                    </Grid>
                    <Grid item xs={12} sm={3}>
                      <Box textAlign="center">
                        <Typography variant="body2" color="text.secondary">
                          Risk Score
                        </Typography>
                        <Typography variant="h6">
                          {prediction.overall_risk_score.toFixed(2)}
                        </Typography>
                      </Box>
                    </Grid>
                    <Grid item xs={12} sm={3}>
                      <Box textAlign="center">
                        <Typography variant="body2" color="text.secondary">
                          Recommendations
                        </Typography>
                        <Typography variant="h6">
                          {prediction.recommendations?.length || 0}
                        </Typography>
                      </Box>
                    </Grid>
                  </Grid>

                  {prediction.risk_factors && prediction.risk_factors.length > 0 && (
                    <Box mt={2}>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        Key Risk Factors:
                      </Typography>
                      <Box display="flex" flexWrap="wrap" gap={0.5}>
                        {prediction.risk_factors.slice(0, 3).map((factor, idx) => (
                          <Chip
                            key={idx}
                            label={factor}
                            size="small"
                            variant="outlined"
                          />
                        ))}
                        {prediction.risk_factors.length > 3 && (
                          <Chip
                            label={`+${prediction.risk_factors.length - 3} more`}
                            size="small"
                            variant="outlined"
                          />
                        )}
                      </Box>
                    </Box>
                  )}

                  {prediction.recommendations && prediction.recommendations.length > 0 && (
                    <Box mt={2}>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        Top Recommendation:
                      </Typography>
                      <Alert
                        severity={prediction.recommendations[0].priority === 'high' ? 'warning' : 'info'}
                        variant="outlined"
                      >
                        <Typography variant="body2">
                          <strong>{prediction.recommendations[0].title}</strong>
                        </Typography>
                        <Typography variant="caption">
                          {prediction.recommendations[0].description}
                        </Typography>
                      </Alert>
                    </Box>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      ) : (
        <Alert severity="info">
          <Typography variant="body1">
            No predictions found. Start by making your first health prediction.
          </Typography>
        </Alert>
      )}
    </Box>
  );
};

export default PredictionHistory;
