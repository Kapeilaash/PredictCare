import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Container, Typography, Box } from '@mui/material';
import { useAuth } from './contexts/AuthContext';
import LoadingSpinner from './components/common/LoadingSpinner';
import Navbar from './components/layout/Navbar';

// Pages
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import DashboardPage from './pages/dashboard/DashboardPage';
import PredictionsPage from './pages/predictions/PredictionsPage';
import ChatPage from './pages/chat/ChatPage';
import ProfilePage from './pages/profile/ProfilePage';
import HealthRecordsPage from './pages/health/HealthRecordsPage';

function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="App">
      {user && <Navbar />}
      <Container maxWidth="lg" sx={{ mt: user ? 4 : 0, mb: 4 }}>
        <Routes>
          {/* Public routes */}
          <Route
            path="/login"
            element={!user ? <LoginPage /> : <Navigate to="/dashboard" />}
          />
          <Route
            path="/register"
            element={!user ? <RegisterPage /> : <Navigate to="/dashboard" />}
          />

          {/* Protected routes */}
          <Route
            path="/dashboard"
            element={user ? <DashboardPage /> : <Navigate to="/login" />}
          />
          <Route
            path="/predictions"
            element={user ? <PredictionsPage /> : <Navigate to="/login" />}
          />
          <Route
            path="/chat"
            element={user ? <ChatPage /> : <Navigate to="/login" />}
          />
          <Route
            path="/profile"
            element={user ? <ProfilePage /> : <Navigate to="/login" />}
          />
          <Route
            path="/health-records"
            element={user ? <HealthRecordsPage /> : <Navigate to="/login" />}
          />

          {/* Default redirect */}
          <Route
            path="/"
            element={<Navigate to={user ? "/dashboard" : "/login"} />}
          />

          {/* Fallback for undefined routes */}
          <Route
            path="*"
            element={
              <Box textAlign="center" mt={4}>
                <Typography variant="h4" gutterBottom>
                  Page Not Found
                </Typography>
                <Typography variant="body1">
                  The page you're looking for doesn't exist.
                </Typography>
              </Box>
            }
          />
        </Routes>
      </Container>
    </div>
  );
}

export default App;
