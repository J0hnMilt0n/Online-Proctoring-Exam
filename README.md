# AI-Based Online Proctoring Exam System

## Overview

A comprehensive AI-powered exam proctoring system that ensures academic integrity during online examinations through real-time monitoring and behavioral analysis.

## Features

### Authentication & Verification

- 🔐 Secure user authentication with JWT
- 🆔 ID Verification
- 👤 AI-based Face Verification
- 📸 Live photo matching with registered profile

### AI Monitoring Capabilities

- 👁️ **Gaze Tracking**: Detects when students look away from screen
- 👥 **Multiple Person Detection**: Alerts if more than one person appears
- 📱 **Object Detection**: Identifies prohibited items (phones, books, notes)
- 🔊 **Audio Analysis**: Monitors for suspicious background noise
- 🖥️ **Screen Monitoring**: Tracks tab switching and window changes

### Exam Management

- 📝 Online exam portal with timed assessments
- ✅ Multiple choice and text-based questions
- 📊 Real-time statistics and warnings dashboard
- 📄 CSV export of proctoring data

### Browser Security

- 🚫 Right-click disabled
- ⌨️ Keyboard shortcuts blocked (Ctrl+C, Ctrl+V, Alt+Tab)
- 🪟 Window resizing detection
- 🔒 Full-screen enforcement

## Tech Stack

### Frontend

- **React** - UI
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Styling
- **React Router** - Navigation
- **Axios** - HTTP client
- **Socket.IO Client** - Real-time communication
- **MediaPipe** - Client-side pose/face detection

### Backend

- **Django** - Web framework
- **Django REST Framework** - API development
- **Django Channels** - WebSocket support
- **PostgreSQL/SQLite** - Database
- **Redis** - Caching and WebSocket backend

### AI/ML Libraries

- **OpenCV** - Image processing
- **MediaPipe** - Face mesh, pose estimation
- **face_recognition** - Face matching
- **DeepFace** - Advanced facial recognition
- **YOLO (Ultralytics)** - Object detection
- **librosa/pyaudio** - Audio analysis
- **NumPy/Pandas** - Data processing

## Project Structure

```
Online Proctoring Exam/
├── frontend/                  # React + Vite application
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API and WebSocket services
│   │   ├── hooks/            # Custom React hooks
│   │   ├── utils/            # Utility functions
│   │   ├── contexts/         # React contexts
│   │   └── assets/           # Images, icons, etc.
│   ├── public/
│   └── package.json
│
├── backend/                   # Django REST Framework
│   ├── proctoring_system/    # Main Django project
│   ├── authentication/       # User auth app
│   ├── exams/               # Exam management app
│   ├── monitoring/          # AI monitoring app
│   ├── ai_models/           # AI processing modules
│   ├── media/               # Uploaded files
│   ├── logs/                # Warning logs and CSVs
│   ├── manage.py
│   └── requirements.txt
│
└── README.md
```

## Installation & Setup

### Prerequisites

- Node.js (v18+)
- Python (3.9+)
- PostgreSQL (optional, SQLite by default)
- Redis (for WebSocket support)

### Backend Setup

1. Navigate to backend directory:

```bash
cd backend
```

2. Create virtual environment:

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create superuser:

```bash
python manage.py createsuperuser
```

6. Start development server:

```bash
python manage.py runserver
```

### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Start development server:

```bash
npm run dev
```

## Usage

1. **Register/Login**: Create an account or login with credentials
2. **ID Verification**: Upload ID document for verification
3. **Face Verification**: Complete facial recognition setup
4. **Access Exam**: Browse available exams and start test
5. **AI Monitoring**: System monitors throughout exam duration
6. **Submit**: Complete and submit exam with proctoring report

## API Endpoints

### Authentication

- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/verify-id/` - ID verification
- `POST /api/auth/verify-face/` - Face verification

### Exams

- `GET /api/exams/` - List available exams
- `GET /api/exams/{id}/` - Get exam details
- `POST /api/exams/{id}/start/` - Start exam session
- `POST /api/exams/{id}/submit/` - Submit exam answers

### Monitoring

- `WebSocket /ws/monitoring/{session_id}/` - Real-time monitoring stream
- `POST /api/monitoring/analyze-frame/` - Analyze video frame
- `GET /api/monitoring/warnings/{session_id}/` - Get warnings
- `GET /api/monitoring/statistics/{session_id}/` - Get session stats

## AI Models & Detection

### Face Verification

Uses face_recognition library with dlib's face encoding to match live face with registered photo.

### Gaze Tracking

MediaPipe Face Mesh detects 468 facial landmarks to calculate eye gaze direction and head pose.

### Person Detection

YOLO or MediaPipe Pose detects multiple people in frame.

### Object Detection

Custom-trained YOLO model identifies prohibited items from database of flagged objects.

### Audio Analysis

Analyzes audio stream for:

- Voice detection (multiple speakers)
- Background noise levels
- Audio anomalies

## Security Features

- JWT-based authentication
- Encrypted video streaming
- Secure WebSocket connections
- CSRF protection
- Rate limiting on API endpoints
- Browser fingerprinting prevention
- Exam session isolation

## Testing

### Backend Tests

```bash
cd backend
python manage.py test
```

### Frontend Tests

```bash
cd frontend
npm run test
```

## Performance Optimization

- Video frame sampling (analyze every 2-3 frames)
- Batch processing of AI models
- Redis caching for frequently accessed data
- Lazy loading of React components
- WebSocket compression
- Database query optimization

## Future Enhancements

- [ ] Mobile app support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Integration with LMS platforms
- [ ] Advanced cheating pattern detection
- [ ] Automated report generation
- [ ] Live proctor intervention system

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is licensed under the MIT License.

## Contact

For questions or support, please open an issue in the repository.

---

**Note**: This system is designed for educational purposes and requires proper consent and privacy compliance when deployed in production environments.
