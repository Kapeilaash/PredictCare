import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Grid,
  Alert,
  Tabs,
  Tab,
  Button,
} from '@mui/material';
import {
  Timeline,
  Assessment,
  Notifications,
  History,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import ApiService from '../../services/api';
import LoadingSpinner from '../../components/common/LoadingSpinner';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`health-tabpanel-${index}`}
      aria-labelledby={`health-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const HealthRecordsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);

  const {
    data: predictionHistory,
    isLoading: historyLoading,
  } = useQuery(
    'all-prediction-history',
    () => ApiService.getPredictionHistory(50, 0),
    {
      refetchOnWindowFocus: false,
    }
  );

  const {
    data: healthTrends,
    isLoading: trendsLoading,
  } = useQuery(
    'health-trends',
    () => ApiService.getHealthTrends(),
    {
      refetchOnWindowFocus: false,
    }
  );

  const {
    data: alertHistory,
    isLoading: alertsLoading,
  } = useQuery(
    'alert-history',
    () => ApiService.getAlertHistory(20),
    {
      refetchOnWindowFocus: false,
    }
  );

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setActiveTab(newValue);
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Health Records
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Comprehensive view of your health data, predictions, and medical history
      </Typography>

      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs
          value={activeTab}
          onChange={handleTabChange}
          aria-label="health records tabs"
          variant="fullWidth"
        >
          <Tab
            icon={<Timeline />}
            label="Health Trends"
            id="health-tab-0"
            aria-controls="health-tabpanel-0"
          />
          <Tab
            icon={<History />}
            label="Prediction History"
            id="health-tab-1"
            aria-controls="health-tabpanel-1"
          />
          <Tab
            icon={<Notifications />}
            label="Alerts & Notifications"
            id="health-tab-2"
            aria-controls="health-tabpanel-2"
          />
        </Tabs>
      </Box>

      <TabPanel value={activeTab} index={0}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Health Trends & Analytics
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Track your health metrics and risk assessments over time
            </Typography>
            
            {trendsLoading ? (
              <LoadingSpinner message="Loading health trends..." />
            ) : healthTrends ? (
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <Alert severity="info">
                    <Typography variant="body2">
                      Health trends analysis shows patterns in your risk assessments and health predictions.
                      Regular monitoring helps identify potential health concerns early.
                    </Typography>
                  </Alert>
                </Grid>
                
                {/* Placeholder for health trends visualization */}
                <Grid item xs={12}>
                  <Box
                    sx={{
                      height: 300,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      border: '2px dashed',
                      borderColor: 'divider',
                      borderRadius: 2,
                      flexDirection: 'column',
                      gap: 2,
                    }}
                  >
                    <Assessment sx={{ fontSize: 48, color: 'action.disabled' }} />
                    <Typography variant="h6" color="text.secondary">
                      Health Trends Visualization
                    </Typography>
                    <Typography variant="body2" color="text.secondary" textAlign="center">
                      Interactive charts and graphs will be displayed here showing your health metrics over time
                    </Typography>
                  </Box>
                </Grid>
              </Grid>
            ) : (
              <Alert severity="info">
                <Typography variant="body1">
                  No health trends data available. Complete health predictions to see trends.
                </Typography>
              </Alert>
            )}
          </CardContent>
        </Card>
      </TabPanel>

      <TabPanel value={activeTab} index={1}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Complete Prediction History
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              All your health predictions and risk assessments
            </Typography>
            
            {historyLoading ? (
              <LoadingSpinner message="Loading prediction history..." />
            ) : predictionHistory && predictionHistory.length > 0 ? (
              <Grid container spacing={2}>
                {predictionHistory.map((prediction: any, index: number) => (
                  <Grid item xs={12} key={prediction.id || index}>
                    <Box
                      sx={{
                        p: 2,
                        border: '1px solid',
                        borderColor: 'divider',
                        borderRadius: 2,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                      }}
                    >
                      <Box>
                        <Typography variant="subtitle1">
                          {prediction.prediction_type?.replace('_', ' ').toUpperCase() || 'Health Prediction'}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          {prediction.created_at ? 
                            new Date(prediction.created_at).toLocaleDateString('en-US', {
                              year: 'numeric',
                              month: 'long',
                              day: 'numeric',
                              hour: '2-digit',
                              minute: '2-digit'
                            }) : 
                            'Date unknown'
                          }
                        </Typography>
                        <Typography variant="body2" sx={{ mt: 1 }}>
                          Risk Score: {prediction.overall_risk_score?.toFixed(2) || 'N/A'} | 
                          Confidence: {prediction.confidence_score ? `${(prediction.confidence_score * 100).toFixed(1)}%` : 'N/A'}
                        </Typography>
                      </Box>
                      <Box
                        className={`risk-indicator risk-${prediction.risk_level || 'moderate'}`}
                      >
                        {prediction.risk_level?.toUpperCase() || 'UNKNOWN'} RISK
                      </Box>
                    </Box>
                  </Grid>
                ))}
              </Grid>
            ) : (
              <Alert severity="info">
                <Typography variant="body1">
                  No prediction history available. Make your first health prediction to see results here.
                </Typography>
              </Alert>
            )}
          </CardContent>
        </Card>
      </TabPanel>

      <TabPanel value={activeTab} index={2}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Alerts & Notifications History
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Health alerts, reminders, and notifications sent to you
            </Typography>
            
            {alertsLoading ? (
              <LoadingSpinner message="Loading alerts..." />
            ) : alertHistory && alertHistory.length > 0 ? (
              <Grid container spacing={2}>
                {alertHistory.map((alert: any, index: number) => (
                  <Grid item xs={12} key={alert.id || index}>
                    <Alert
                      severity={alert.alert_type === 'emergency' ? 'error' : 
                              alert.alert_type === 'warning' ? 'warning' : 'info'}
                      sx={{ mb: 1 }}
                    >
                      <Typography variant="subtitle2">
                        {alert.alert_type?.toUpperCase() || 'NOTIFICATION'}
                      </Typography>
                      <Typography variant="body2">
                        {alert.message || 'No message available'}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {alert.sent_at ? 
                          new Date(alert.sent_at).toLocaleDateString('en-US', {
                            year: 'numeric',
                            month: 'short',
                            day: 'numeric',
                            hour: '2-digit',
                            minute: '2-digit'
                          }) : 
                          'Date unknown'
                        } | Status: {alert.status || 'Unknown'}
                      </Typography>
                    </Alert>
                  </Grid>
                ))}
              </Grid>
            ) : (
              <Alert severity="info">
                <Typography variant="body1">
                  No alerts or notifications available.
                </Typography>
              </Alert>
            )}
          </CardContent>
        </Card>
      </TabPanel>

      <Box mt={4} textAlign="center">
        <Button variant="outlined" href="/predictions">
          Make New Prediction
        </Button>
      </Box>
    </Container>
  );
};

export default HealthRecordsPage;
