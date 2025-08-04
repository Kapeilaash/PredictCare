import React, { useState, useEffect, useRef } from 'react';
import {
  Container,
  Box,
  Typography,
  TextField,
  Button,
  Card,
  CardContent,
  Alert,
  CircularProgress,
  Avatar,
  IconButton,
} from '@mui/material';
import {
  Send,
  SmartToy,
  Person,
  Warning,
  LocalHospital,
} from '@mui/icons-material';
import { useMutation, useQuery } from 'react-query';
import ApiService from '../../services/api';
import { ChatMessage, ChatSession } from '../../types';
import toast from 'react-hot-toast';

const ChatPage: React.FC = () => {
  const [message, setMessage] = useState('');
  const [currentSessionId, setCurrentSessionId] = useState<string>('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const { data: chatSessions } = useQuery(
    'chat-sessions',
    () => ApiService.getChatSessions(),
    {
      refetchOnWindowFocus: false,
    }
  );

  const sendMessageMutation = useMutation(
    (data: { message: string; session_id?: string }) => ApiService.sendChatMessage(data),
    {
      onSuccess: (response) => {
        // Add user message
        const userMessage: ChatMessage = {
          role: 'user',
          content: message,
          timestamp: new Date().toISOString(),
        };

        // Add assistant response
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: response.response || response.message,
          timestamp: response.timestamp || new Date().toISOString(),
        };

        setMessages(prev => [...prev, userMessage, assistantMessage]);
        setCurrentSessionId(response.session_id);
        setMessage('');

        // Handle emergency detection
        if (response.emergency_detected) {
          toast.error('Emergency situation detected! Please seek immediate medical attention!');
        } else if (response.requires_medical_attention) {
          toast('This situation may require medical attention. Consider consulting a healthcare provider.', {
            icon: '⚠️',
            duration: 6000,
          });
        }
      },
      onError: (error: any) => {
        toast.error(error.response?.data?.detail || 'Failed to send message');
      },
    }
  );

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;

    sendMessageMutation.mutate({
      message: message.trim(),
      session_id: currentSessionId || undefined,
    });
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const startNewChat = () => {
    setMessages([]);
    setCurrentSessionId('');
    setMessage('');
  };

  const formatTime = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 4 }}>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" component="h1" gutterBottom>
            Health Assistant Chat
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Chat with our AI health assistant for medical information and guidance
          </Typography>
        </Box>
        <Button variant="outlined" onClick={startNewChat}>
          New Chat
        </Button>
      </Box>

      <Alert severity="warning" sx={{ mb: 3 }}>
        <Typography variant="body2">
          <strong>Medical Disclaimer:</strong> This AI assistant provides general health information only. 
          It cannot diagnose conditions or replace professional medical advice. In case of emergency, 
          call your local emergency number immediately.
        </Typography>
      </Alert>

      <Card sx={{ height: '60vh', display: 'flex', flexDirection: 'column' }}>
        <CardContent sx={{ flex: 1, display: 'flex', flexDirection: 'column', p: 0 }}>
          {/* Messages Container */}
          <Box
            sx={{
              flex: 1,
              overflowY: 'auto',
              p: 2,
              backgroundColor: '#f8f9fa',
            }}
          >
            {messages.length === 0 ? (
              <Box
                display="flex"
                alignItems="center"
                justifyContent="center"
                height="100%"
                flexDirection="column"
                color="text.secondary"
              >
                <SmartToy sx={{ fontSize: 48, mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Welcome to Health Assistant
                </Typography>
                <Typography variant="body2" textAlign="center">
                  Ask me about symptoms, health conditions, medications, or general health advice.
                  I'm here to help with your health-related questions!
                </Typography>
              </Box>
            ) : (
              <Box>
                {messages.map((msg, index) => (
                  <Box
                    key={index}
                    display="flex"
                    justifyContent={msg.role === 'user' ? 'flex-end' : 'flex-start'}
                    mb={2}
                  >
                    <Box
                      sx={{
                        maxWidth: '75%',
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: 1,
                        flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
                      }}
                    >
                      <Avatar
                        sx={{
                          width: 32,
                          height: 32,
                          bgcolor: msg.role === 'user' ? 'primary.main' : 'secondary.main',
                        }}
                      >
                        {msg.role === 'user' ? <Person /> : <SmartToy />}
                      </Avatar>
                      <Box
                        sx={{
                          bgcolor: msg.role === 'user' ? 'primary.main' : 'white',
                          color: msg.role === 'user' ? 'white' : 'text.primary',
                          p: 2,
                          borderRadius: 2,
                          boxShadow: 1,
                        }}
                      >
                        <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                          {msg.content}
                        </Typography>
                        <Typography
                          variant="caption"
                          sx={{
                            opacity: 0.7,
                            display: 'block',
                            mt: 0.5,
                          }}
                        >
                          {formatTime(msg.timestamp)}
                        </Typography>
                      </Box>
                    </Box>
                  </Box>
                ))}
                <div ref={messagesEndRef} />
              </Box>
            )}
          </Box>

          {/* Input Area */}
          <Box
            component="form"
            onSubmit={handleSubmit}
            sx={{
              p: 2,
              borderTop: '1px solid',
              borderColor: 'divider',
              backgroundColor: 'white',
            }}
          >
            <Box display="flex" gap={1} alignItems="flex-end">
              <TextField
                fullWidth
                multiline
                maxRows={4}
                placeholder="Type your health question here..."
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={sendMessageMutation.isLoading}
                variant="outlined"
                size="small"
              />
              <IconButton
                type="submit"
                disabled={!message.trim() || sendMessageMutation.isLoading}
                color="primary"
                sx={{ p: 1 }}
              >
                {sendMessageMutation.isLoading ? (
                  <CircularProgress size={24} />
                ) : (
                  <Send />
                )}
              </IconButton>
            </Box>
          </Box>
        </CardContent>
      </Card>

      <Box mt={2}>
        <Typography variant="caption" color="text.secondary" display="block" textAlign="center">
          <LocalHospital sx={{ fontSize: 16, verticalAlign: 'middle', mr: 0.5 }} />
          For medical emergencies, contact your local emergency services immediately
        </Typography>
      </Box>
    </Container>
  );
};

export default ChatPage;
