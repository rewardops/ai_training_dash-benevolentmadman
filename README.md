# AI Training Dashboard

A comprehensive analytics dashboard for e-commerce data with AI-powered query processing.

## Features

- **Interactive Analytics**: Query your e-commerce data using natural language
- **Real-time Visualizations**: Charts and graphs that update dynamically
- **AI Integration**: Connect to real AI services (OpenAI, GitHub Copilot) or use mock mode
- **WebSocket Communication**: Real-time updates between frontend and backend
- **Comprehensive Testing**: Full test coverage for frontend and backend components

## Quick Start

### Frontend (React)
```bash
cd frontend
npm install
npm start
# Opens http://localhost:3000
```

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
# API available at http://localhost:8000
```

## AI Integration

By default, the application uses **mock AI responses** for development. To connect to real AI services:

1. **OpenAI Integration** (Recommended):
   - Get API key from [OpenAI Platform](https://platform.openai.com/api-keys)
   - Copy `backend/.env.example` to `backend/.env`
   - Add: `OPENAI_API_KEY=sk-your-key-here`

2. **GitHub Copilot Integration**:
   - Generate token at [GitHub Settings](https://github.com/settings/personal-access-tokens)
   - Add: `GITHUB_TOKEN=ghp_your-token-here`

See [AI_INTEGRATION_SETUP.md](AI_INTEGRATION_SETUP.md) for detailed instructions.

## Architecture

- **Frontend**: React 18 with Chart.js for visualizations
- **Backend**: FastAPI with WebSocket support
- **AI Agent**: ReAct pattern with LangGraph state machine
- **Database**: PostgreSQL (configurable)

## Testing

### Frontend Tests
```bash
cd frontend
npm test
# All 34 tests should pass
```

### Backend Tests
```bash
cd backend
python -m pytest
```

## Development Features

- **Hot Reload**: Both frontend and backend support live reloading
- **Error Handling**: Graceful fallbacks from real AI to mock responses
- **Logging**: Comprehensive logging for debugging
- **CORS**: Configured for local development

## Project Structure

```
├── frontend/               # React application
│   ├── src/components/    # Reusable components
│   ├── src/context/       # React context providers
│   └── src/pages/         # Main application pages
├── backend/               # FastAPI application
│   ├── app/agents/        # AI agent implementation
│   ├── app/integrations/  # External service integrations
│   ├── app/websocket/     # WebSocket handlers
│   └── tests/             # Backend tests
└── docs/                  # Documentation
```

## Contributing

1. Run tests before submitting changes
2. Follow the existing code style
3. Update documentation for new features
4. Test both mock and real AI modes

## License

MIT License - see LICENSE file for details
