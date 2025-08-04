import React, { useState } from 'react';
import {
  Container,
  Typography,
  Box,
  Card,
  CardContent,
  TextField,
  Button,
  Grid,
  Avatar,
  Alert,
  CircularProgress,
  Divider,
  Chip,
} from '@mui/material';
import {
  Person,
  Edit,
  Save,
  Cancel,
} from '@mui/icons-material';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import { useAuth } from '../../contexts/AuthContext';
import ApiService from '../../services/api';
import { UserProfile } from '../../types';
import toast from 'react-hot-toast';

const ProfilePage: React.FC = () => {
  const { user, updateUser } = useAuth();
  const queryClient = useQueryClient();
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState<Partial<UserProfile>>({
    first_name: '',
    last_name: '',
    date_of_birth: '',
    gender: '',
    phone: '',
    emergency_contact: '',
    medical_history: [],
    allergies: [],
    current_medications: [],
  });

  const {
    data: userProfile,
    isLoading,
    isError,
  } = useQuery(
    'user-profile',
    () => ApiService.getUserProfile(),
    {
      onSuccess: (data) => {
        setFormData(data.profile || {});
      },
      refetchOnWindowFocus: false,
    }
  );

  const updateProfileMutation = useMutation(
    (profileData: Partial<UserProfile>) => ApiService.updateUserProfile(profileData),
    {
      onSuccess: (data) => {
        toast.success('Profile updated successfully!');
        updateUser({ profile: data.profile });
        queryClient.invalidateQueries('user-profile');
        setIsEditing(false);
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to update profile');
      },
    }
  );

  const handleChange = (field: keyof UserProfile) => (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    setFormData({
      ...formData,
      [field]: event.target.value,
    });
  };

  const handleArrayChange = (field: keyof UserProfile, value: string) => {
    if (!value.trim()) return;
    
    const currentArray = (formData[field] as string[]) || [];
    setFormData({
      ...formData,
      [field]: [...currentArray, value.trim()],
    });
  };

  const removeArrayItem = (field: keyof UserProfile, index: number) => {
    const currentArray = (formData[field] as string[]) || [];
    setFormData({
      ...formData,
      [field]: currentArray.filter((_, i) => i !== index),
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateProfileMutation.mutate(formData);
  };

  const handleCancel = () => {
    setFormData(userProfile?.profile || {});
    setIsEditing(false);
  };

  if (isLoading) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  if (isError) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
        <Alert severity="error">
          Failed to load profile data. Please try again later.
        </Alert>
      </Container>
    );
  }

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        Profile Settings
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Manage your personal information and health profile
      </Typography>

      <Card>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between" mb={3}>
            <Box display="flex" alignItems="center" gap={2}>
              <Avatar sx={{ width: 64, height: 64, bgcolor: 'primary.main' }}>
                <Person sx={{ fontSize: 32 }} />
              </Avatar>
              <Box>
                <Typography variant="h6">
                  {formData.first_name && formData.last_name
                    ? `${formData.first_name} ${formData.last_name}`
                    : user?.username || 'User'}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {user?.email}
                </Typography>
                <Chip
                  label={user?.role?.toUpperCase()}
                  size="small"
                  color="primary"
                  variant="outlined"
                />
              </Box>
            </Box>
            <Button
              variant={isEditing ? "outlined" : "contained"}
              startIcon={isEditing ? <Cancel /> : <Edit />}
              onClick={() => setIsEditing(!isEditing)}
              disabled={updateProfileMutation.isLoading}
            >
              {isEditing ? 'Cancel' : 'Edit Profile'}
            </Button>
          </Box>

          <Divider sx={{ mb: 3 }} />

          <Box component="form" onSubmit={handleSubmit}>
            <Grid container spacing={3}>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="First Name"
                  value={formData.first_name || ''}
                  onChange={handleChange('first_name')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Last Name"
                  value={formData.last_name || ''}
                  onChange={handleChange('last_name')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Date of Birth"
                  type="date"
                  value={formData.date_of_birth || ''}
                  onChange={handleChange('date_of_birth')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                  InputLabelProps={{ shrink: true }}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Gender"
                  value={formData.gender || ''}
                  onChange={handleChange('gender')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Phone Number"
                  value={formData.phone || ''}
                  onChange={handleChange('phone')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Emergency Contact"
                  value={formData.emergency_contact || ''}
                  onChange={handleChange('emergency_contact')}
                  disabled={!isEditing}
                  variant={isEditing ? "outlined" : "filled"}
                />
              </Grid>
            </Grid>

            {/* Medical History */}
            <Box mt={4}>
              <Typography variant="h6" gutterBottom>
                Medical History
              </Typography>
              <Box display="flex" flexWrap="wrap" gap={1} mb={2}>
                {(formData.medical_history || []).map((condition, index) => (
                  <Chip
                    key={index}
                    label={condition}
                    onDelete={isEditing ? () => removeArrayItem('medical_history', index) : undefined}
                    color="primary"
                    variant="outlined"
                  />
                ))}
                {(!formData.medical_history || formData.medical_history.length === 0) && (
                  <Typography variant="body2" color="text.secondary">
                    No medical history recorded
                  </Typography>
                )}
              </Box>
              {isEditing && (
                <TextField
                  fullWidth
                  label="Add Medical Condition"
                  placeholder="Press Enter to add"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleArrayChange('medical_history', (e.target as HTMLInputElement).value);
                      (e.target as HTMLInputElement).value = '';
                    }
                  }}
                />
              )}
            </Box>

            {/* Allergies */}
            <Box mt={4}>
              <Typography variant="h6" gutterBottom>
                Allergies
              </Typography>
              <Box display="flex" flexWrap="wrap" gap={1} mb={2}>
                {(formData.allergies || []).map((allergy, index) => (
                  <Chip
                    key={index}
                    label={allergy}
                    onDelete={isEditing ? () => removeArrayItem('allergies', index) : undefined}
                    color="warning"
                    variant="outlined"
                  />
                ))}
                {(!formData.allergies || formData.allergies.length === 0) && (
                  <Typography variant="body2" color="text.secondary">
                    No allergies recorded
                  </Typography>
                )}
              </Box>
              {isEditing && (
                <TextField
                  fullWidth
                  label="Add Allergy"
                  placeholder="Press Enter to add"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleArrayChange('allergies', (e.target as HTMLInputElement).value);
                      (e.target as HTMLInputElement).value = '';
                    }
                  }}
                />
              )}
            </Box>

            {/* Current Medications */}
            <Box mt={4}>
              <Typography variant="h6" gutterBottom>
                Current Medications
              </Typography>
              <Box display="flex" flexWrap="wrap" gap={1} mb={2}>
                {(formData.current_medications || []).map((medication, index) => (
                  <Chip
                    key={index}
                    label={medication}
                    onDelete={isEditing ? () => removeArrayItem('current_medications', index) : undefined}
                    color="secondary"
                    variant="outlined"
                  />
                ))}
                {(!formData.current_medications || formData.current_medications.length === 0) && (
                  <Typography variant="body2" color="text.secondary">
                    No current medications recorded
                  </Typography>
                )}
              </Box>
              {isEditing && (
                <TextField
                  fullWidth
                  label="Add Medication"
                  placeholder="Press Enter to add"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleArrayChange('current_medications', (e.target as HTMLInputElement).value);
                      (e.target as HTMLInputElement).value = '';
                    }
                  }}
                />
              )}
            </Box>

            {isEditing && (
              <Box mt={4} display="flex" gap={2} justifyContent="flex-end">
                <Button
                  variant="outlined"
                  onClick={handleCancel}
                  disabled={updateProfileMutation.isLoading}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  variant="contained"
                  startIcon={updateProfileMutation.isLoading ? <CircularProgress size={16} /> : <Save />}
                  disabled={updateProfileMutation.isLoading}
                >
                  Save Changes
                </Button>
              </Box>
            )}
          </Box>
        </CardContent>
      </Card>
    </Container>
  );
};

export default ProfilePage;
