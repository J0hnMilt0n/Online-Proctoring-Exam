# Setup and Installation Guide

## Project Overview

This is a complete AI-based online proctoring exam system with:

- Backend: Django REST Framework with AI monitoring
- Frontend: React + Vite + Tailwind CSS
- Real-time monitoring via WebSockets
- Face detection, gaze tracking, object detection, and audio analysis

## Prerequisites

### Backend Requirements

- Python 3.9+
- PostgreSQL (optional, SQLite is configured by default)
- Redis (for WebSocket support)

### Frontend Requirements

- Node.js 18+
- npm or yarn

## Backend Setup

### Step 1: Navigate to Backend Directory

```powershell
cd backend
```

### Step 2: Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

**Note**: Some packages like `dlib` and `face_recognition` require C++ build tools. Install them from:

- Visual Studio Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- Or use pre-built wheels from: https://www.lfd.uci.edu/~gohlke/pythonlibs/

### Step 4: Configure Environment Variables

```powershell
cp .env.example .env
```

Edit `.env` file with your settings.

### Step 5: Run Migrations

```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser

```powershell
python manage.py createsuperuser
```

### Step 7: Start Development Server

```powershell
# Terminal 1: Django server
python manage.py runserver

# Terminal 2: Daphne (for WebSockets)
daphne -b 0.0.0.0 -p 8001 proctoring_system.asgi:application

# Terminal 3: Redis (if not running as service)
redis-server
```

## Frontend Setup

### Step 1: Navigate to Frontend Directory

```powershell
cd frontend
```

### Step 2: Install Dependencies

```powershell
npm install
```

### Step 3: Start Development Server

```powershell
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Testing the System

### 1. Create Test Exam (via Django Admin)

1. Go to `http://localhost:8000/admin`
2. Login with superuser credentials
3. Create an Exam with questions

### 2. Test User Flow

1. Register a new user
2. Complete ID verification
3. Complete face verification
4. Access available exams
5. Start exam (enters proctoring mode)
6. Complete and submit exam
7. View results and statistics

## Key Features

### Authentication

- JWT-based authentication
- User registration and login
- ID document verification
- Facial recognition verification

### Exam Management

- Create and manage exams
- Multiple question types (MCQ, Text, True/False)
- Timed exams with auto-submission
- Real-time answer saving

### AI Proctoring

- **Face Detection**: Ensures student presence
- **Gaze Tracking**: Detects looking away from screen
- **Person Detection**: Alerts for multiple people
- **Object Detection**: Identifies prohibited items
- **Audio Analysis**: Detects voice and background noise
- **Environment Analysis**: Monitors lighting conditions

### Browser Security

- Fullscreen enforcement
- Right-click disabled
- Keyboard shortcuts blocked
- Tab switching detection
- Window blur detection

### Statistics & Reporting

- Real-time warnings
- Integrity score calculation
- Risk level assessment
- CSV export of warnings
- Comprehensive session reports

## API Endpoints

### Authentication

- POST `/api/auth/register/` - Register
- POST `/api/auth/login/` - Login
- POST `/api/auth/verify-id/` - Verify ID
- POST `/api/auth/verify-face/` - Verify Face
- GET `/api/auth/profile/` - Get Profile

### Exams

- GET `/api/exams/` - List exams
- GET `/api/exams/{id}/` - Exam details
- POST `/api/exams/{id}/start/` - Start exam
- POST `/api/exams/submit-answer/` - Submit answer
- POST `/api/exams/submit-exam/` - Submit exam

### Monitoring

- POST `/api/monitoring/analyze-frame/` - Analyze frame
- GET `/api/monitoring/warnings/{session_id}/` - Get warnings
- GET `/api/monitoring/statistics/{session_id}/` - Get statistics
- GET `/api/monitoring/export-warnings/{session_id}/` - Export CSV

### WebSocket

- WS `/ws/monitoring/{session_id}/` - Real-time monitoring

## Troubleshooting

### Common Issues

**1. dlib installation fails**

- Download pre-built wheel from https://github.com/sachadee/Dlib
- Install: `pip install dlib-19.24.2-cp39-cp39-win_amd64.whl`

**2. Redis connection error**

- Ensure Redis is running
- Windows: Download from https://github.com/microsoftarchive/redis/releases

**3. WebSocket not connecting**

- Check if Daphne is running
- Verify CORS settings in Django settings

**4. Face recognition slow**

- Reduce frame analysis interval in settings
- Use lower resolution for webcam

## Production Deployment

### Backend

1. Set DEBUG=False in settings
2. Configure PostgreSQL database
3. Set up Nginx/Apache as reverse proxy
4. Use Gunicorn + Daphne for serving
5. Configure SSL certificates
6. Set up Celery for background tasks

### Frontend

1. Build production bundle: `npm run build`
2. Serve from Nginx or CDN
3. Configure environment variables

## License

MIT License

## Support

For issues and questions, please open a GitHub issue.
