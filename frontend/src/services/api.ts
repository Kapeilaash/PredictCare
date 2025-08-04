import axios, { AxiosInstance, AxiosResponse } from 'axios';
import toast from 'react-hot-toast';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api',
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000, // 30 seconds timeout
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor to handle errors
    this.api.interceptors.response.use(
      (response: AxiosResponse) => {
        return response;
      },
      (error) => {
        if (error.code === 'ECONNABORTED') {
          toast.error('Request timeout. Please check your connection.');
        } else if (error.response?.status === 401) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
          toast.error('Session expired. Please login again.');
        } else if (error.response?.status === 403) {
          toast.error('Access denied. You do not have permission to perform this action.');
        } else if (error.response?.status === 404) {
          toast.error('Requested resource not found.');
        } else if (error.response?.status === 500) {
          toast.error('Server error. Please try again later.');
        } else if (error.response?.data?.detail) {
          toast.error(error.response.data.detail);
        } else if (error.message === 'Network Error') {
          toast.error('Unable to connect to the server. Please check if the backend is running.');
        } else {
          toast.error('An unexpected error occurred. Please try again.');
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth methods
  async login(credentials: { email: string; password: string }) {
    const response = await this.api.post('/auth/login', credentials);
    return response.data;
  }

  async register(userData: {
    email: string;
    username: string;
    password: string;
    role?: string;
  }) {
    const response = await this.api.post('/auth/register', userData);
    return response.data;
  }

  async getCurrentUser() {
    const response = await this.api.get('/auth/me');
    return response.data;
  }

  // User methods
  async getUserProfile() {
    const response = await this.api.get('/users/profile');
    return response.data;
  }

  async updateUserProfile(profileData: any) {
    const response = await this.api.put('/users/profile', profileData);
    return response.data;
  }

  // Prediction methods
  async predictHeartDisease(data: any) {
    const response = await this.api.post('/predictions/heart-disease', data);
    return response.data;
  }

  async predictDiabetes(data: any) {
    const response = await this.api.post('/predictions/diabetes', data);
    return response.data;
  }

  async getPredictionHistory(limit?: number, skip?: number) {
    const params = new URLSearchParams();
    if (limit) params.append('limit', limit.toString());
    if (skip) params.append('skip', skip.toString());
    
    const response = await this.api.get(`/predictions/history?${params}`);
    return response.data;
  }

  // Chat methods
  async sendChatMessage(data: { message: string; session_id?: string }) {
    const response = await this.api.post('/chat/send', data);
    return response.data;
  }

  async getChatSessions() {
    const response = await this.api.get('/chat/sessions');
    return response.data;
  }

  async getChatSession(sessionId: string) {
    const response = await this.api.get(`/chat/session/${sessionId}`);
    return response.data;
  }

  async endChatSession(sessionId: string) {
    const response = await this.api.post(`/chat/session/${sessionId}/end`);
    return response.data;
  }

  async submitChatFeedback(sessionId: string, rating: number) {
    const response = await this.api.post(`/chat/session/${sessionId}/feedback`, {
      rating,
    });
    return response.data;
  }

  // Dashboard methods
  async getDashboardOverview(days?: number) {
    const params = days ? `?days=${days}` : '';
    const response = await this.api.get(`/dashboard/overview${params}`);
    return response.data;
  }

  async getHealthTrends(predictionType?: string, days?: number) {
    const params = new URLSearchParams();
    if (predictionType) params.append('prediction_type', predictionType);
    if (days) params.append('days', days.toString());
    
    const response = await this.api.get(`/dashboard/health-trends?${params}`);
    return response.data;
  }

  // Alert methods
  async sendRiskAlert(predictionId: string) {
    const response = await this.api.post('/alerts/send-risk-alert', {
      prediction_id: predictionId,
    });
    return response.data;
  }

  async scheduleReminder(reminderDate: string, message: string) {
    const response = await this.api.post('/alerts/schedule-reminder', {
      reminder_date: reminderDate,
      message,
    });
    return response.data;
  }

  async getAlertHistory(limit?: number) {
    const params = limit ? `?limit=${limit}` : '';
    const response = await this.api.get(`/alerts/history${params}`);
    return response.data;
  }

  async updateAlertPreferences(preferences: any) {
    const response = await this.api.post('/alerts/preferences', preferences);
    return response.data;
  }

  async getAlertPreferences() {
    const response = await this.api.get('/alerts/preferences');
    return response.data;
  }

  async notifyEmergencyContact(message: string) {
    const response = await this.api.post('/alerts/emergency-contact', {
      message,
    });
    return response.data;
  }
}

export default new ApiService();
