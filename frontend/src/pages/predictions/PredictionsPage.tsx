import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  Button,
  Grid,
  Tab,
  Tabs,
  Alert,
} from '@mui/material';
import {
  Favorite,
  Bloodtype,
  History,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import ApiService from '../../services/api';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import HeartDiseaseForm from '../../components/predictions/HeartDiseaseForm';
import DiabetesForm from '../../components/predictions/DiabetesForm';
import PredictionHistory from '../../components/predictions/PredictionHistory';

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
      id={`prediction-tabpanel-${index}`}
      aria-labelledby={`prediction-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const PredictionsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);

  const {
    data: predictionHistory,
    isLoading: historyLoading,
    refetch: refetchHistory,
  } = useQuery(
    'prediction-history',
    () => ApiService.getPredictionHistory(10, 0),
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
        Health Predictions
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Use AI-powered models to predict potential health risks based on your medical data
      </Typography>

      <Alert severity="info" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>Disclaimer:</strong> These predictions are for informational purposes only and should not replace professional medical advice. 
          Always consult with a healthcare provider for medical decisions.
        </Typography>
      </Alert>

      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs
          value={activeTab}
          onChange={handleTabChange}
          aria-label="prediction tabs"
          variant="fullWidth"
        >
          <Tab
            icon={<Favorite />}
            label="Heart Disease"
            id="prediction-tab-0"
            aria-controls="prediction-tabpanel-0"
          />
          <Tab
            icon={<Bloodtype />}
            label="Diabetes"
            id="prediction-tab-1"
            aria-controls="prediction-tabpanel-1"
          />
          <Tab
            icon={<History />}
            label="History"
            id="prediction-tab-2"
            aria-controls="prediction-tabpanel-2"
          />
        </Tabs>
      </Box>

      <TabPanel value={activeTab} index={0}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Heart Disease Risk Assessment
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Enter your cardiovascular health data to assess your risk of heart disease.
            </Typography>
            <HeartDiseaseForm onPredictionComplete={() => refetchHistory()} />
          </CardContent>
        </Card>
      </TabPanel>

      <TabPanel value={activeTab} index={1}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Diabetes Risk Assessment
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Provide your health metrics to evaluate your risk of developing diabetes.
            </Typography>
            <DiabetesForm onPredictionComplete={() => refetchHistory()} />
          </CardContent>
        </Card>
      </TabPanel>

      <TabPanel value={activeTab} index={2}>
        <Card>
          <CardContent>
            <Typography variant="h6" gutterBottom>
              Prediction History
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              View your previous health predictions and track trends over time.
            </Typography>
            {historyLoading ? (
              <LoadingSpinner message="Loading prediction history..." />
            ) : (
              <PredictionHistory predictions={predictionHistory || []} />
            )}
          </CardContent>
        </Card>
      </TabPanel>
    </Container>
  );
};

export default PredictionsPage;
