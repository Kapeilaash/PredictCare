# Install backend dependencies
cd backend
python -m pip install --upgrade pip
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install

# Set up environment variables
cd ../backend
copy .env.example .env
# Edit .env file with your configuration

# Start the backend server (in one terminal)
cd backend
uvicorn main:app --reload

# Start the frontend server (in another terminal)
cd frontend
npm start
