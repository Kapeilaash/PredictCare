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
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { useMutation } from 'react-query';
import ApiService from '../../services/api';
import { HeartDiseaseInput, PredictionResult } from '../../types';
import toast from 'react-hot-toast';

interface HeartDiseaseFormProps {
  onPredictionComplete: () => void;
}

const HeartDiseaseForm: React.FC<HeartDiseaseFormProps> = ({ onPredictionComplete }) => {
  const [formData, setFormData] = useState<HeartDiseaseInput>({
    age: 50,
    sex: 1,
    chest_pain_type: 0,
    resting_blood_pressure: 120,
    cholesterol: 200,
    fasting_blood_sugar: 0,
    resting_ecg: 0,
    max_heart_rate: 150,
    exercise_angina: 0,
    st_depression: 0,
    st_slope: 0,
    vessels_colored: 0,
    thalassemia: 0,
  });
  const [result, setResult] = useState<PredictionResult | null>(null);

  const mutation = useMutation(
    (data: HeartDiseaseInput) => ApiService.predictHeartDisease(data),
    {
      onSuccess: (data) => {
        setResult(data);
        toast.success('Heart disease prediction completed!');
        onPredictionComplete();
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Prediction failed');
      },
    }
  );

  const handleChange = (field: keyof HeartDiseaseInput) => (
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
      age: 50,
      sex: 1,
      chest_pain_type: 0,
      resting_blood_pressure: 120,
      cholesterol: 200,
      fasting_blood_sugar: 0,
      resting_ecg: 0,
      max_heart_rate: 150,
      exercise_angina: 0,
      st_depression: 0,
      st_slope: 0,
      vessels_colored: 0,
      thalassemia: 0,
    });
  };

  if (result) {
    return (
      <Card sx={{ mt: 2 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Heart Disease Prediction Result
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
            label="Age"
            type="number"
            value={formData.age}
            onChange={handleChange('age')}
            inputProps={{ min: 1, max: 120 }}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Sex</InputLabel>
            <Select
              value={formData.sex}
              label="Sex"
              onChange={(e) => setFormData({ ...formData, sex: Number(e.target.value) })}
            >
              <MenuItem value={0}>Female</MenuItem>
              <MenuItem value={1}>Male</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Chest Pain Type</InputLabel>
            <Select
              value={formData.chest_pain_type}
              label="Chest Pain Type"
              onChange={(e) => setFormData({ ...formData, chest_pain_type: Number(e.target.value) })}
            >
              <MenuItem value={0}>Typical Angina</MenuItem>
              <MenuItem value={1}>Atypical Angina</MenuItem>
              <MenuItem value={2}>Non-Anginal Pain</MenuItem>
              <MenuItem value={3}>Asymptomatic</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Resting Blood Pressure (mmHg)"
            type="number"
            value={formData.resting_blood_pressure}
            onChange={handleChange('resting_blood_pressure')}
            inputProps={{ min: 50, max: 250 }}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Cholesterol (mg/dl)"
            type="number"
            value={formData.cholesterol}
            onChange={handleChange('cholesterol')}
            inputProps={{ min: 100, max: 600 }}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Fasting Blood Sugar &gt; 120 mg/dl</InputLabel>
            <Select
              value={formData.fasting_blood_sugar}
              label="Fasting Blood Sugar > 120 mg/dl"
              onChange={(e) => setFormData({ ...formData, fasting_blood_sugar: Number(e.target.value) })}
            >
              <MenuItem value={0}>No</MenuItem>
              <MenuItem value={1}>Yes</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <TextField
            fullWidth
            label="Maximum Heart Rate"
            type="number"
            value={formData.max_heart_rate}
            onChange={handleChange('max_heart_rate')}
            inputProps={{ min: 60, max: 220 }}
            required
          />
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Exercise Induced Angina</InputLabel>
            <Select
              value={formData.exercise_angina}
              label="Exercise Induced Angina"
              onChange={(e) => setFormData({ ...formData, exercise_angina: Number(e.target.value) })}
            >
              <MenuItem value={0}>No</MenuItem>
              <MenuItem value={1}>Yes</MenuItem>
            </Select>
          </FormControl>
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
            'Predict Heart Disease Risk'
          )}
        </Button>
      </Box>
    </Box>
  );
};

export default HeartDiseaseForm;
