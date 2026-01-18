# Todo App with AI Chatbot

A full-stack todo application with an AI-powered chatbot assistant for natural language task management.

## Features

### Core Features
- User authentication (register, login, logout)
- Task management (create, read, update, delete)
- Task completion tracking
- Responsive dark-themed UI

### AI Chatbot (Phase 3)
- Natural language task creation ("Add buy groceries")
- Conversational task querying ("Show my pending tasks")
- Natural language task completion ("Mark task 3 as done")
- Task updates via chat ("Update task 2 to buy milk")
- Task deletion via chat ("Delete task 5")
- Persistent conversation history

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLModel** - SQL database ORM with Pydantic validation
- **PostgreSQL** - Production database
- **Cohere API** - AI/NLU for chatbot
- **JWT** - Authentication tokens

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first styling
- **React Hooks** - State management

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Cohere API key (for chatbot features)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your settings
```

Required environment variables:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/todoapp
SECRET_KEY=your-secret-key-here
COHERE_API_KEY=your-cohere-api-key
COHERE_MODEL=command-r-plus
MAX_CONVERSATION_HISTORY=50
```

5. Run database migrations:
```bash
alembic upgrade head
```

6. Start the server:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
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

3. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Usage

### Task Management UI
1. Register a new account or login
2. Use the dashboard to create, view, edit, and delete tasks
3. Mark tasks as complete using the checkbox

### AI Chatbot
1. Click the chat icon in the bottom-right corner
2. Type natural language commands:
   - "Add buy groceries"
   - "Show my tasks"
   - "What's pending?"
   - "Mark task 3 as done"
   - "Delete task 5"
   - "Update task 2 to buy milk"

## API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user

### Task Endpoints
- `GET /api/tasks` - List all tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks/{id}` - Get task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

### Chat Endpoint
- `POST /api/{user_id}/chat` - Send chat message

Full API documentation available at `http://localhost:8000/docs`

## Project Structure

```
todoApp/
├── backend/
│   ├── src/
│   │   ├── ai/                  # AI chatbot module
│   │   │   ├── agents/          # Specialized agents
│   │   │   ├── llm/             # Cohere client
│   │   │   └── mcp/             # MCP tools
│   │   ├── api/                 # API routes
│   │   │   ├── routes/
│   │   │   ├── schemas/
│   │   │   └── middleware/
│   │   ├── core/                # Config, database
│   │   ├── models/              # Database models
│   │   └── services/            # Business logic
│   ├── alembic/                 # DB migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js pages
│   │   ├── components/          # React components
│   │   │   ├── auth/
│   │   │   ├── chat/
│   │   │   └── tasks/
│   │   └── lib/                 # Utilities
│   └── package.json
├── specs/                       # Feature specifications
└── README.md
```

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- User isolation (users can only access their own data)
- Rate limiting on chat endpoint (5 requests/minute)
- Input validation on all endpoints
- CORS configuration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License
