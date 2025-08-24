# MindEase Project Structure

## 📁 Directory Overview

```
mindEase/
├── 📁 main/                          # Main Django application
│   ├── 📁 migrations/                # Database migrations
│   ├── 📁 services/                  # Business logic services
│   │   ├── __init__.py              # Services package
│   │   ├── chat_service.py          # Chat and AI logic
│   │   ├── user_service.py          # User management
│   │   └── openai_client.py         # Gemini AI integration
│   ├── 📁 static/                    # Frontend assets
│   │   ├── 📁 css/                   # Stylesheets
│   │   ├── 📁 js/                    # JavaScript files
│   │   └── 📁 img/                   # Images and icons
│   ├── 📁 templates/                 # HTML templates
│   ├── admin.py                      # Django admin configuration
│   ├── apps.py                       # App configuration
│   ├── consumers.py                  # WebSocket consumers
│   ├── models.py                     # Database models
│   ├── routing.py                    # WebSocket routing
│   ├── urls.py                       # URL patterns
│   └── views.py                      # HTTP views
├── 📁 mindEase/                      # Project configuration
│   ├── __init__.py                   # Project package
│   ├── asgi.py                       # ASGI configuration
│   ├── settings.py                   # Django settings
│   ├── urls.py                       # Project URLs
│   └── wsgi.py                       # WSGI configuration
├── 📁 logs/                          # Application logs
├── 📁 media/                         # User uploads
├── 📁 staticfiles/                   # Collected static files
├── .env.example                      # Environment template
├── env.example                       # Environment template
├── manage.py                         # Django management
├── PROJECT_STRUCTURE.md              # This file
├── README.md                         # Project documentation
├── requirements.txt                  # Python dependencies
└── db.sqlite3                        # SQLite database
```

## 🔧 Key Components

### 1. Services Layer (`main/services/`)
- **chat_service.py**: Handles AI chat logic, crisis detection, and conversation management
- **user_service.py**: User authentication, profile management, and authorization
- **openai_client.py**: Google Gemini AI integration with error handling

### 2. Models (`main/models.py`)
- **Profile**: Extended user information with role-based access
- **Conversation**: Chat sessions and metadata
- **Message**: Individual messages with emotional analysis
- **MoodLog**: User emotional state tracking
- **CrisisFlag**: Safety monitoring and intervention
- **Activity**: Wellness exercises and activities
- **UserActivity**: User completion tracking
- **WellnessGoal**: Personal mental health objectives

### 3. Views (`main/views.py`)
- **Authentication**: Login, signup, and logout
- **Chat API**: AI chat endpoints and conversation management
- **User Management**: Doctor listings and profile access
- **Dashboard**: Patient mood tracking and analytics

### 4. WebSocket (`main/consumers.py`)
- **DoctorChatConsumer**: Real-time doctor-patient communication
- **Authentication**: Secure WebSocket connections
- **Message Handling**: Real-time message processing and storage

### 5. Configuration (`mindEase/`)
- **settings.py**: Environment-based configuration
- **asgi.py**: Async support for WebSockets
- **urls.py**: Project-level URL routing

## 🚀 Architecture Patterns

### Service-Oriented Architecture
- **Separation of Concerns**: Business logic separated from views
- **Reusability**: Services can be used across different views
- **Testability**: Easy to unit test business logic
- **Maintainability**: Clear structure for future development

### Model-View-Service (MVS)
- **Models**: Data structure and validation
- **Views**: HTTP request handling and response
- **Services**: Business logic and external integrations

### WebSocket Architecture
- **Real-time Communication**: Instant messaging between users
- **Authentication**: Secure WebSocket connections
- **Scalability**: Redis backend for production scaling

## 🔒 Security Features

### Authentication & Authorization
- **Session Management**: Secure user sessions
- **Role-based Access**: Patient vs. Doctor permissions
- **Input Validation**: Comprehensive data sanitization

### Crisis Detection
- **Keyword Monitoring**: Automatic safety protocol enforcement
- **Intervention**: Immediate crisis response and flagging
- **Escalation**: Human review for high-risk situations

## 📊 Data Flow

### Chat Flow
1. User sends message via HTTP API
2. Chat service processes message through AI
3. Crisis detection analyzes content
4. Response generated and stored
5. Mood tracking updated automatically

### WebSocket Flow
1. User connects to WebSocket
2. Authentication verified
3. Real-time messages exchanged
4. Messages stored in database
5. Broadcast to connected users

## 🧪 Testing Structure

### Test Organization
- **Unit Tests**: Individual service and model testing
- **Integration Tests**: API endpoint testing
- **WebSocket Tests**: Real-time communication testing

### Test Coverage
- **Services**: Business logic validation
- **Models**: Data integrity and validation
- **Views**: API response and error handling
- **Consumers**: WebSocket functionality

## 🚀 Deployment Structure

### Development
- **SQLite**: Local development database
- **In-Memory Channels**: Local WebSocket support
- **Debug Mode**: Development-friendly settings

### Production
- **PostgreSQL**: Production database
- **Redis**: WebSocket scaling and caching
- **Static Files**: Collected and served via CDN
- **Environment Variables**: Secure configuration management

## 📈 Monitoring & Logging

### Log Structure
- **Application Logs**: User actions and system events
- **Error Logs**: Exception tracking and debugging
- **Access Logs**: API usage and performance metrics

### Health Monitoring
- **Database**: Connection and query performance
- **AI Services**: API availability and response times
- **WebSockets**: Connection status and message throughput

## 🔄 Migration Strategy

### Database Migrations
- **Version Control**: All schema changes tracked
- **Rollback Support**: Safe database updates
- **Data Preservation**: Migration safety checks

### Code Deployment
- **Zero Downtime**: Blue-green deployment support
- **Rollback**: Quick reversion capability
- **Monitoring**: Deployment health checks

## 🎯 Future Enhancements

### Planned Features
- **Mobile App**: React Native integration
- **Analytics Dashboard**: Advanced reporting and insights
- **Integration APIs**: Third-party service connections
- **Multi-language Support**: Internationalization

### Scalability Improvements
- **Microservices**: Service decomposition
- **Load Balancing**: Horizontal scaling support
- **Caching**: Redis and CDN optimization
- **Queue Management**: Background task processing 