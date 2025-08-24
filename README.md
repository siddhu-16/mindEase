# MindEase - AI-Powered Mental Health Companion

A comprehensive mental health application that provides AI-powered chat support, professional doctor consultations, mood tracking, and wellness activities.

## 🚀 Features

- **AI Chat Companion (AURA)**: 24/7 mental health support with crisis detection
- **Professional Consultations**: Connect with licensed mental health professionals
- **Mood Tracking**: Monitor emotional patterns and stress levels
- **Wellness Activities**: Guided meditation, breathing exercises, and more
- **Real-time Chat**: WebSocket-based communication for instant messaging
- **Crisis Intervention**: Automatic detection and response to high-risk situations
- **User Management**: Separate interfaces for patients and healthcare providers

## 🏗️ Architecture

### Backend (Django)
- **Django 5.2+**: Modern web framework with async support
- **Channels**: WebSocket support for real-time communication
- **REST Framework**: API endpoints for frontend integration
- **PostgreSQL/SQLite**: Flexible database support

### AI Integration
- **Google Gemini**: Advanced AI model for mental health conversations
- **Crisis Detection**: Keyword-based safety monitoring
- **Emotional Analysis**: Stress level assessment and mood tracking

### Frontend
- **Responsive Design**: Mobile-first approach
- **Real-time Updates**: Live chat and notifications
- **Modern UI/UX**: Clean, accessible interface

## 📋 Requirements

- Python 3.8+
- Django 5.2+
- PostgreSQL (recommended) or SQLite
- Redis (for production WebSocket scaling)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd mindEase
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Django Settings
DJANGO_SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DATABASE_ENGINE=django.db.backends.sqlite3
DATABASE_NAME=db.sqlite3

# API Keys
GEMINI_API_KEY=your-gemini-api-key-here

# Channel Layers
CHANNEL_LAYER_BACKEND=channels.layers.InMemoryChannelLayer
REDIS_URL=redis://localhost:6379

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

### Production Settings

For production deployment:

1. Set `DEBUG=False`
2. Use PostgreSQL database
3. Configure Redis for WebSocket scaling
4. Set secure CORS origins
5. Use environment-specific secret keys

## 🗄️ Database Models

### Core Models
- **User & Profile**: Extended user information with role-based access
- **Conversation**: Chat sessions between users and AI/doctors
- **Message**: Individual chat messages with metadata
- **MoodLog**: Emotional state tracking and analysis
- **CrisisFlag**: Safety monitoring and intervention tracking

### Wellness Models
- **Activity**: Wellness exercises and activities
- **UserActivity**: User completion tracking
- **WellnessGoal**: Personal mental health objectives

## 🔌 API Endpoints

### Authentication
- `POST /auth/` - User login/signup
- `GET /logout/` - User logout

### Chat
- `GET /api/chat` - Initialize chat session
- `POST /api/chat` - Send message to AI
- `GET /api/conversation/<id>/` - Get conversation history

### User Management
- `GET /api/doctors/` - List available doctors
- `POST /api/chat_with_doctor/` - Send message to doctor
- `GET /api/dashboard/` - Patient dashboard data

### WebSocket
- `ws/doctor_chat/<user_id>/<doctor_id>/` - Real-time doctor-patient chat

## 🧠 AI Integration

### AURA Chatbot
- **Persona**: Compassionate, professional mental health companion
- **Capabilities**: 
  - Emotional support and active listening
  - Crisis detection and intervention
  - Stress level assessment
  - Coping strategy suggestions
- **Safety**: Automatic crisis flagging and emergency contact recommendations

### Crisis Detection
- **Keywords**: Suicide, self-harm, abuse indicators
- **Response**: Immediate crisis intervention protocols
- **Escalation**: Automatic flagging for human review

## 🔒 Security Features

- **Authentication**: Session-based user management
- **Authorization**: Role-based access control (patient/doctor)
- **Input Validation**: Comprehensive data sanitization
- **CORS Protection**: Configurable cross-origin restrictions
- **Crisis Monitoring**: Automatic safety protocol enforcement

## 🚀 Deployment

### Development
```bash
python manage.py runserver
```

### Production
1. **Static Files**
   ```bash
   python manage.py collectstatic
   ```

2. **Database**
   ```bash
   python manage.py migrate
   ```

3. **WebSocket Scaling**
   - Configure Redis backend
   - Use production ASGI server (Daphne/Uvicorn)

4. **Environment**
   - Set production environment variables
   - Configure reverse proxy (Nginx)
   - Enable HTTPS

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test main

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 📊 Monitoring

### Logging
- **File Logging**: Rotating log files in `logs/` directory
- **Console Logging**: Development debugging
- **Structured Logging**: JSON format for production

### Health Checks
- Database connectivity
- AI service availability
- WebSocket connection status

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

**Important**: This application is designed to provide mental health support and is NOT a replacement for professional medical care. In crisis situations, always contact emergency services or a mental health professional immediately.

## 🆘 Crisis Resources

- **US National Suicide Prevention Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741
- **Emergency Services**: 911 (US) or your local emergency number

## 📞 Support

For technical support or questions about the application:
- Create an issue in the repository
- Contact the development team
- Check the documentation

---

**Built with ❤️ for mental health awareness and support** 