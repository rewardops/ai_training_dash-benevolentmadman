# Comprehensive Architectural Plan
## RewardOps AI-Powered Admin Home Page with Natural Language Analytics

### Executive Summary
This document outlines the complete architectural plan for transforming the RewardOps admin home page into a dynamic, intelligent "mission control" system. The solution integrates a natural language analytics engine with real-time data visualization capabilities, allowing non-technical users to query the system in plain English and receive interactive data visualizations.

## 1. System Architecture Overview

### Core Components
- **Frontend**: React-based dashboard with real-time WebSocket communication
- **Backend**: FastAPI server with ReAct agent orchestration
- **Database**: PostgreSQL with MCP Database Toolbox integration
- **Real-time Communication**: WebSocket-based API with structured message types
- **AI Engine**: LangGraph-based ReAct agent for natural language processing

### Technology Stack
- **Frontend**: React, TypeScript, Chart.js, WebSocket client
- **Backend**: FastAPI, Python, LangGraph, MCP clients
- **Database**: PostgreSQL (already configured with pangea database)
- **Real-time**: WebSocket (ws library)
- **AI/ML**: OpenAI/LLM integration via MCP
- **Infrastructure**: Docker, docker-compose

## 2. Project Structure

```
ai_training_dash/
├── backend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── websocket_handler.py
│   │   │   └── routes.py
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── react_agent.py
│   │   │   └── orchestration_graph.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── message_types.py
│   │   │   └── database_models.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── mcp_client.py
│   │   │   ├── database_service.py
│   │   │   └── visualization_service.py
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   └── helpers.py
│   │   └── main.py
│   ├── tests/
│   │   ├── test_websocket.py
│   │   ├── test_react_agent.py
│   │   └── test_database_service.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface/
│   │   │   │   ├── index.tsx
│   │   │   │   ├── MessageBubble.tsx
│   │   │   │   └── ChatInput.tsx
│   │   │   ├── Visualizations/
│   │   │   │   ├── index.tsx
│   │   │   │   ├── ChartRenderer.tsx
│   │   │   │   └── MarkdownRenderer.tsx
│   │   │   └── Dashboard/
│   │   │       ├── index.tsx
│   │   │       └── MetricsPanel.tsx
│   │   ├── services/
│   │   │   ├── websocketService.ts
│   │   │   └── messageTypes.ts
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts
│   │   │   └── useChat.ts
│   │   ├── utils/
│   │   │   └── helpers.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── tests/
│   │   ├── components/
│   │   │   └── ChatInterface.test.tsx
│   │   └── services/
│   │       └── websocketService.test.ts
│   ├── package.json
│   ├── tsconfig.json
│   ├── Dockerfile
│   └── jest.config.js
├── docs/
│   ├── sequence_diagrams.md
│   ├── websocket_api_contract.md
│   ├── deployment_guide.md
│   └── user_guide.md
├── .vscode/
│   └── mcp.json
├── docker-compose.yml
├── Makefile
├── README.md
└── tasklist.md
```

## 3. Sequence Diagrams

### 3.1 User Query Processing Flow

```mermaid
sequenceDiagram
    participant User as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant LLM as LLM Service

    User->>UI: Enter natural language query
    UI->>WS: Send query via WebSocket
    WS->>Agent: Forward query to ReAct Agent

    Note over Agent: Query Analysis Phase
    Agent->>LLM: Analyze query intent
    LLM-->>Agent: Return query structure

    Note over Agent: Planning Phase
    Agent->>Agent: Generate execution plan
    Agent->>WS: Send STATUS_UPDATE (Planning)
    WS->>UI: Forward status update
    UI->>User: Show "Analyzing query..."

    Note over Agent: Database Query Phase
    Agent->>MCP: Request database schema
    MCP->>DB: Query table structure
    DB-->>MCP: Return schema info
    MCP-->>Agent: Return schema data

    Agent->>LLM: Generate SQL query
    LLM-->>Agent: Return SQL query

    Agent->>MCP: Execute SQL query
    MCP->>DB: Execute query
    DB-->>MCP: Return results
    MCP-->>Agent: Return data

    Agent->>WS: Send STATUS_UPDATE (Processing data)
    WS->>UI: Forward status update
    UI->>User: Show "Processing data..."

    Note over Agent: Visualization Generation Phase
    Agent->>LLM: Generate visualization config
    LLM-->>Agent: Return Chart.js config

    Agent->>WS: Send SUCCESS with visualization
    WS->>UI: Forward success response
    UI->>User: Render interactive chart
```

### 3.2 Error Handling Flow

```mermaid
sequenceDiagram
    participant User as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL

    User->>UI: Enter ambiguous query
    UI->>WS: Send query via WebSocket
    WS->>Agent: Forward query

    Agent->>MCP: Attempt database operation
    MCP->>DB: Execute malformed query
    DB-->>MCP: Return SQL error
    MCP-->>Agent: Return error details

    Agent->>Agent: Analyze error and retry

    alt Recoverable Error
        Agent->>Agent: Generate alternative approach
        Agent->>WS: Send STATUS_UPDATE (Retrying)
        WS->>UI: Forward status
        Agent->>MCP: Retry with corrected query
        MCP-->>Agent: Return successful result
        Agent->>WS: Send SUCCESS
    else Unrecoverable Error
        Agent->>WS: Send ERROR with details
        WS->>UI: Forward error
        UI->>User: Display helpful error message
    end
```

### 3.3 Real-time Dashboard Updates

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL

    Note over UI: Dashboard initialization
    UI->>WS: Connect WebSocket
    UI->>WS: Request dashboard metrics

    WS->>Agent: Process metrics request
    Agent->>MCP: Query key metrics
    MCP->>DB: Execute metrics queries
    DB-->>MCP: Return metric data
    MCP-->>Agent: Return data
    Agent->>WS: Send SUCCESS with metrics
    WS->>UI: Forward metrics
    UI->>Admin: Display live dashboard

    Note over Agent: Periodic updates (every 30s)
    loop Every 30 seconds
        Agent->>MCP: Query updated metrics
        MCP->>DB: Execute queries
        DB-->>MCP: Return fresh data
        MCP-->>Agent: Return data
        Agent->>WS: Send STATUS_UPDATE with new data
        WS->>UI: Forward updates
        UI->>Admin: Update dashboard in real-time
    end
```

## 4. Robust WebSocket API Contract

### 4.1 Message Type Definitions

#### SUCCESS Message Type
```typescript
interface SuccessMessage {
  type: "SUCCESS";
  requestId: string;
  timestamp: string; // ISO 8601
  payload: {
    data: any;
    visualization?: {
      type: "chart" | "table" | "markdown";
      config: ChartConfiguration | TableConfiguration | MarkdownConfiguration;
    };
    metadata?: {
      executionTime: number;
      recordCount?: number;
      query?: string;
    };
  };
}
```

#### ERROR Message Type
```typescript
interface ErrorMessage {
  type: "ERROR";
  requestId: string;
  timestamp: string; // ISO 8601
  error: {
    code: string;
    message: string;
    details?: any;
    retryable: boolean;
    suggestions?: string[];
  };
}
```

#### STATUS_UPDATE Message Type
```typescript
interface StatusUpdateMessage {
  type: "STATUS_UPDATE";
  requestId?: string; // Optional for broadcast updates
  timestamp: string; // ISO 8601
  status: "analyzing" | "planning" | "querying" | "processing" | "generating" | "completed" | "failed";
  context: {
    stage: string;
    progress: number; // 0-100
    message: string;
    estimatedTimeRemaining?: number; // seconds
    currentTask?: string;
  };
}
```

### 4.2 Client-to-Server Message Types

#### Query Request
```typescript
interface QueryRequest {
  type: "QUERY";
  requestId: string;
  timestamp: string;
  payload: {
    query: string;
    context?: {
      userId: string;
      preferences?: UserPreferences;
      previousQueries?: string[];
    };
  };
}
```

#### Dashboard Request
```typescript
interface DashboardRequest {
  type: "DASHBOARD_METRICS";
  requestId: string;
  timestamp: string;
  payload: {
    timeRange?: {
      start: string; // ISO 8601
      end: string; // ISO 8601
    };
    metrics?: string[]; // Specific metrics to fetch
    refresh?: boolean;
  };
}
```

#### Subscribe to Updates
```typescript
interface SubscribeRequest {
  type: "SUBSCRIBE";
  requestId: string;
  timestamp: string;
  payload: {
    channel: string; // e.g., "dashboard_metrics", "alerts"
    filters?: any;
  };
}
```

### 4.3 Visualization Configuration Types

#### Chart Configuration
```typescript
interface ChartConfiguration {
  type: "bar" | "line" | "pie" | "doughnut" | "scatter" | "area";
  data: {
    labels: string[];
    datasets: ChartDataset[];
  };
  options: {
    responsive: boolean;
    plugins: {
      title: {
        display: boolean;
        text: string;
      };
      legend: {
        display: boolean;
        position: "top" | "bottom" | "left" | "right";
      };
    };
    scales?: any;
    interaction?: any;
  };
}
```

#### Table Configuration
```typescript
interface TableConfiguration {
  columns: {
    key: string;
    label: string;
    type: "string" | "number" | "date" | "currency";
    sortable: boolean;
    format?: string;
  }[];
  data: Record<string, any>[];
  pagination?: {
    enabled: boolean;
    pageSize: number;
    currentPage: number;
    totalRecords: number;
  };
  sorting?: {
    column: string;
    direction: "asc" | "desc";
  };
}
```

#### Markdown Configuration
```typescript
interface MarkdownConfiguration {
  content: string;
  options?: {
    sanitize: boolean;
    linkTarget: "_blank" | "_self";
    codeHighlighting: boolean;
  };
}
```

### 4.4 Error Codes and Handling

#### Error Code Definitions
```typescript
enum ErrorCodes {
  // Query Related
  INVALID_QUERY = "INVALID_QUERY",
  QUERY_TIMEOUT = "QUERY_TIMEOUT",
  QUERY_TOO_COMPLEX = "QUERY_TOO_COMPLEX",

  // Database Related
  DATABASE_CONNECTION_ERROR = "DATABASE_CONNECTION_ERROR",
  DATABASE_QUERY_ERROR = "DATABASE_QUERY_ERROR",
  INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS",

  // System Related
  RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED",
  INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR",
  SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE",

  // Authentication/Authorization
  UNAUTHORIZED = "UNAUTHORIZED",
  FORBIDDEN = "FORBIDDEN",
  SESSION_EXPIRED = "SESSION_EXPIRED"
}
```

### 4.5 Connection Management

#### Heartbeat/Ping-Pong
```typescript
interface PingMessage {
  type: "PING";
  timestamp: string;
}

interface PongMessage {
  type: "PONG";
  timestamp: string;
}
```

#### Connection Events
```typescript
interface ConnectionEstablished {
  type: "CONNECTION_ESTABLISHED";
  sessionId: string;
  timestamp: string;
  serverInfo: {
    version: string;
    capabilities: string[];
  };
}

interface ConnectionError {
  type: "CONNECTION_ERROR";
  timestamp: string;
  error: {
    code: string;
    message: string;
    retryAfter?: number; // seconds
  };
}
```

## 5. ReAct Agent Architecture

### 5.1 Agent Decision Flow
```python
# Pseudocode for ReAct Agent Logic
class ReActAgent:
    def process_query(self, query: str) -> AgentResponse:
        # 1. REASONING: Analyze the query
        intent = self.analyze_intent(query)

        # 2. ACTION: Plan the approach
        plan = self.create_execution_plan(intent)

        # 3. OBSERVATION: Execute and gather data
        for step in plan.steps:
            if step.type == "database_query":
                data = self.execute_database_query(step)
            elif step.type == "data_processing":
                data = self.process_data(step, data)
            elif step.type == "visualization":
                visualization = self.generate_visualization(step, data)

        # 4. REASONING: Evaluate results
        if self.validate_results(data, visualization):
            return SuccessResponse(data, visualization)
        else:
            return self.retry_with_alternative_approach()
```

### 5.2 LangGraph Orchestration
```python
# LangGraph state machine for query processing
from langgraph import StateGraph, END

def create_agent_graph():
    graph = StateGraph()

    # Define states
    graph.add_node("analyze_query", analyze_query_node)
    graph.add_node("plan_execution", plan_execution_node)
    graph.add_node("query_database", query_database_node)
    graph.add_node("process_data", process_data_node)
    graph.add_node("generate_visualization", generate_visualization_node)
    graph.add_node("validate_results", validate_results_node)

    # Define transitions
    graph.add_edge("analyze_query", "plan_execution")
    graph.add_edge("plan_execution", "query_database")
    graph.add_edge("query_database", "process_data")
    graph.add_edge("process_data", "generate_visualization")
    graph.add_edge("generate_visualization", "validate_results")

    # Conditional edges for error handling and retries
    graph.add_conditional_edges(
        "validate_results",
        should_retry,
        {
            "retry": "plan_execution",
            "success": END,
            "error": END
        }
    )

    return graph.compile()
```

## 6. Database Integration Strategy

### 6.1 MCP Database Toolbox Integration
- Leverage existing PostgreSQL connection configured in mcp.json
- Use MCP postgres_toolbox for secure database operations
- Implement schema introspection for dynamic query generation
- Support for complex analytical queries across merchant, user, and redemption data

### 6.2 Sample Business Queries Support
The system will handle queries like:
- "Show me the top 10 merchants by redemption volume this month"
- "What's the average transaction value by user segment?"
- "Display redemption trends over the past 6 months"
- "Which products have the highest ROI?"
- "Compare performance between different merchant categories"

## 7. Security and Performance Considerations

### 7.1 Security Measures
- Input validation and SQL injection prevention
- Rate limiting on WebSocket connections
- Authentication and authorization integration
- Audit logging for all database queries
- Data sanitization for visualizations

### 7.2 Performance Optimizations
- Query result caching
- Database connection pooling
- Asynchronous processing for long-running queries
- Progressive data loading for large datasets
- WebSocket connection management and cleanup

### 7.3 Scalability Planning
- Horizontal scaling support for backend services
- Database query optimization strategies
- CDN integration for static assets
- Load balancing for WebSocket connections

## 8. Development Phases

### Phase 1: Foundation (Task 1-2)
- Research and validate MCP toolchain
- Create failing test suites
- Implement basic skeleton code

### Phase 2: Core Backend (Task 3)
- Implement ReAct agent with LangGraph
- Integrate MCP clients
- Build WebSocket API handlers
- Database query generation and execution

### Phase 3: Frontend Development (Task 4)
- Build React chat interface
- Implement WebSocket communication
- Create visualization rendering components
- Real-time dashboard implementation

### Phase 4: Integration and Deployment (Task 5)
- End-to-end testing with Playwright
- Docker containerization
- Documentation and deployment scripts
- Performance optimization and monitoring

## 9. Success Metrics

### Technical Metrics
- Query response time < 3 seconds for 95% of requests
- WebSocket connection stability > 99.5%
- Support for 50+ concurrent users
- Database query success rate > 99%

### Business Metrics
- Reduction in custom report requests to engineering by 80%
- User adoption rate > 70% within first month
- Average session time increase of 150%
- User satisfaction score > 4.5/5

## 10. Risk Mitigation

### Technical Risks
- **Database performance**: Implement query optimization and caching
- **WebSocket reliability**: Add reconnection logic and fallback mechanisms
- **AI response accuracy**: Implement validation layers and human feedback loops
- **Scalability concerns**: Design with microservices architecture in mind

### Business Risks
- **User adoption**: Provide comprehensive training and intuitive UI/UX
- **Data accuracy**: Implement data validation and audit trails
- **Security vulnerabilities**: Regular security audits and penetration testing

This comprehensive architectural plan provides a solid foundation for building the AI-powered admin home page that will transform how the RewardOps team interacts with their platform data.
