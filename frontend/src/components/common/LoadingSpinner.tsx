import React from 'react';
import { CircularProgress, Box } from '@mui/material';

interface LoadingSpinnerProps {
  size?: number;
  message?: string;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ 
  size = 40, 
  message = 'Loading...' 
}) => {
  return (
    <Box 
      display="flex" 
      flexDirection="column" 
      alignItems="center" 
      justifyContent="center" 
      minHeight="200px"
      gap={2}
    >
      <CircularProgress size={size} />
      {message && (
        <Box color="text.secondary" fontSize="0.875rem">
          {message}
        </Box>
      )}
    </Box>
  );
};

export default LoadingSpinner;
