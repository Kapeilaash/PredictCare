#!/bin/bash

# Install backend dependencies
cd backend
python -m pip install --upgrade pip
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install

# Set up environment variables
cd ../backend
cp .env.example .env
echo "Please edit the .env file with your configuration"

# Instructions
echo "Setup complete!"
echo ""
echo "To start the application:"
echo "1. Terminal 1: cd backend && uvicorn main:app --reload"
echo "2. Terminal 2: cd frontend && npm start"
echo ""
echo "Make sure to:"
echo "- Configure MongoDB connection in backend/.env"
echo "- Update API keys if using external services"
