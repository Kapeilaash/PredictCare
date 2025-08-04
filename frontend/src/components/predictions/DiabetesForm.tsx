import React, { useState } from 'react';
import {
  Box,
  Grid,
  TextField,
  Button,
  Typography,
  Alert,
  Card,
  CardContent,
  CircularProgress,
} from '@mui/material';
import { useMutation } from 'react-query';
import ApiService from '../../services/api';
import { DiabetesInput, PredictionResult } from '../../types';
import toast from 'react-hot-toast';

interface DiabetesFormProps {
  onPredictionComplete: () => void;
}

const DiabetesForm: React.FC<DiabetesFormProps> = ({ onPredictionComplete }) => {
  const [formData, setFormData] = useState<DiabetesInput>({
    pregnancies: 0,
    glucose: 120,
    blood_pressure: 80,
    skin_thickness: 20,
    insulin: 80,
    bmi: 25,
    diabetes_pedigree: 0.5,
    age: 30,
  });
  const [result, setResult] = useState<PredictionResult | null>(null);

  const mutation = useMutation(
    (data: DiabetesInput) => ApiService.predictDiabetes(data),
    {
      onSuccess: (data) => {
        setResult(data);
        toast.success('Diabetes prediction completed!');
        onPredictionComplete();
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Prediction failed');
      },
    }
  );

  const handleChange = (field: keyof DiabetesInput) => (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    setFormData({
      ...formData,
      [field]: Number(event.target.value),
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    mutation.mutate(formData);
  };

  const resetForm = () => {
    setResult(null);
    setFormData({
      pregnancies: 0,
      glucose: 120,
      blood_pressure: 80,
      skin_thickness: 20,
      insulin: 80,
      bmi: 25,
      diabetes_pedigree: 0.5,
      age: 30,
    });
  };

  if (result) {
    return (
      <Card sx={{ mt: 2 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Diabetes Prediction Result
          </Typography>
          <Box sx={{ mb: 2 }}>
            <Typography variant="body1">
              Risk Level: <span className={`risk-indicator risk-${result.risk_level}`}>
                {result.risk_level.toUpperCase()}
              </span>
            </Typography>
            <Typography variant="body1" sx={{ mt: 1 }}>
              Confidence Score: {(result.confidence_score * 100).toFixed(1)}%
            </Typography>
            <Typography variant="body1" sx={{ mt: 1 }}>
              Overall Risk Score: {result.overall_risk_score.toFixed(2)}
            </Typography>
          </Box>
          
          {result.recommendations && result.recommendations.length > 0 && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Recommendations:
              </Typography>
              {result.recommendations.map((rec, index) => (
                <Alert
                  key={index}
                  severity={rec.priority === 'high' ? 'warning' : 'info'}
                  sx={{ mb: 1 }}
                >
                  <Typography variant="subtitle2">{rec.title}</Typography>
                  <Typography variant="body2">{rec.description}</Typography>
                </Alert>
              ))}
            </Box>
          )}
          
          <Button
            variant="outlined"
            onClick={resetForm}
            sx={{ mt: 2 }}
          >
            Make Another Prediction
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Box component="form" onSubmit={handleSubmit}>
      <Grid container spacing={3}>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Number of Pregnancies"
            type="number"
            value={formData.pregnancies}
            onChange={handleChange('pregnancies')}
            inputProps={{ min: 0, max: 20 }}
            helperText="For males, enter 0"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Glucose Level (mg/dL)"
            type="number"
            value={formData.glucose}
            onChange={handleChange('glucose')}
            inputProps={{ min: 0, max: 300 }}
            helperText="Plasma glucose concentration after 2-hour oral glucose tolerance test"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Blood Pressure (mmHg)"
            type="number"
            value={formData.blood_pressure}
            onChange={handleChange('blood_pressure')}
            inputProps={{ min: 0, max: 200 }}
            helperText="Diastolic blood pressure"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Skin Thickness (mm)"
            type="number"
            value={formData.skin_thickness}
            onChange={handleChange('skin_thickness')}
            inputProps={{ min: 0, max: 99 }}
            helperText="Triceps skin fold thickness"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Insulin Level (mu U/ml)"
            type="number"
            value={formData.insulin}
            onChange={handleChange('insulin')}
            inputProps={{ min: 0, max: 846 }}
            helperText="2-Hour serum insulin"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="BMI (kg/m²)"
            type="number"
            value={formData.bmi}
            onChange={handleChange('bmi')}
            inputProps={{ min: 0, max: 70, step: 0.1 }}
            helperText="Body mass index (weight in kg/(height in m)²)"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Diabetes Pedigree Function"
            type="number"
            value={formData.diabetes_pedigree}
            onChange={handleChange('diabetes_pedigree')}
            inputProps={{ min: 0, max: 5, step: 0.001 }}
            helperText="Genetic likelihood based on family history"
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Age (years)"
            type="number"
            value={formData.age}
            onChange={handleChange('age')}
            inputProps={{ min: 1, max: 120 }}
            required
          />
        </Grid>
      </Grid>
      
      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'center' }}>
        <Button
          type="submit"
          variant="contained"
          size="large"
          disabled={mutation.isLoading}
          sx={{ minWidth: 200 }}
        >
          {mutation.isLoading ? (
            <CircularProgress size={24} />
          ) : (
            'Predict Diabetes Risk'
          )}
        </Button>
      </Box>
    </Box>
  );
};

export default DiabetesForm;
