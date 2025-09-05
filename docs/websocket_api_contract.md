# WebSocket API Contract
## RewardOps Real-time Communication Protocol

### Overview
This document defines the complete WebSocket API contract for real-time communication between the React frontend and FastAPI backend in the RewardOps AI-powered admin dashboard.

## Message Format Standard

All messages follow a consistent JSON structure with mandatory fields:

```typescript
interface BaseMessage {
  type: string;
  timestamp: string; // ISO 8601 format
  requestId?: string; // UUID v4, optional for broadcasts
}
```

## Client-to-Server Messages

### 1. QUERY - Natural Language Analytics Request

```typescript
interface QueryMessage extends BaseMessage {
  type: "QUERY";
  requestId: string; // Required for tracking
  payload: {
    query: string; // Natural language query
    context?: {
      userId: string;
      sessionId: string;
      previousQueries?: string[]; // Last 5 queries for context
      preferences?: {
        visualizationType?: "auto" | "chart" | "table" | "both";
        timeZone?: string;
        currency?: string;
      };
    };
    options?: {
      timeout?: number; // Max execution time in seconds (default: 30)
      maxRecords?: number; // Limit result set size (default: 1000)
      includeMetadata?: boolean; // Include query execution details
    };
  };
}
```

**Example:**
```json
{
  "type": "QUERY",
  "requestId": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2025-09-05T14:30:00.000Z",
  "payload": {
    "query": "Show me the top 10 merchants by redemption volume this month",
    "context": {
      "userId": "admin123",
      "sessionId": "sess_456",
      "preferences": {
        "visualizationType": "auto",
        "timeZone": "America/New_York"
      }
    },
    "options": {
      "maxRecords": 10,
      "includeMetadata": true
    }
  }
}
```

### 2. DASHBOARD_METRICS - Request Dashboard Data

```typescript
interface DashboardMetricsMessage extends BaseMessage {
  type: "DASHBOARD_METRICS";
  requestId: string;
  payload: {
    metrics: string[]; // Specific metrics to fetch
    timeRange?: {
      start: string; // ISO 8601
      end: string; // ISO 8601
      period?: "hour" | "day" | "week" | "month"; // Aggregation period
    };
    filters?: {
      merchantIds?: string[];
      userSegments?: string[];
      productCategories?: string[];
    };
    refresh?: boolean; // Force refresh from database
  };
}
```

**Example:**
```json
{
  "type": "DASHBOARD_METRICS",
  "requestId": "789e0123-e89b-12d3-a456-426614174001",
  "timestamp": "2025-09-05T14:30:00.000Z",
  "payload": {
    "metrics": ["total_redemptions", "revenue", "active_users", "conversion_rate"],
    "timeRange": {
      "start": "2025-09-01T00:00:00.000Z",
      "end": "2025-09-05T23:59:59.999Z",
      "period": "day"
    },
    "refresh": false
  }
}
```

### 3. SUBSCRIBE - Subscribe to Real-time Updates

```typescript
interface SubscribeMessage extends BaseMessage {
  type: "SUBSCRIBE";
  requestId: string;
  payload: {
    channels: string[]; // e.g., ["dashboard_metrics", "alerts", "system_status"]
    filters?: {
      eventTypes?: string[];
      severity?: "low" | "medium" | "high" | "critical";
    };
  };
}
```

### 4. UNSUBSCRIBE - Unsubscribe from Updates

```typescript
interface UnsubscribeMessage extends BaseMessage {
  type: "UNSUBSCRIBE";
  requestId: string;
  payload: {
    channels: string[];
  };
}
```

### 5. PING - Connection Health Check

```typescript
interface PingMessage extends BaseMessage {
  type: "PING";
  payload?: {
    clientTime: string; // For latency calculation
  };
}
```

## Server-to-Client Messages

### 1. SUCCESS - Successful Operation Response

```typescript
interface SuccessMessage extends BaseMessage {
  type: "SUCCESS";
  requestId: string;
  payload: {
    data: any; // Query results or operation data
    visualization?: VisualizationConfig;
    metadata: {
      executionTime: number; // Milliseconds
      recordCount?: number;
      queryGenerated?: string; // SQL query that was executed
      cacheHit?: boolean;
      dataSource?: string;
      lastUpdated?: string; // ISO 8601
    };
    pagination?: {
      currentPage: number;
      totalPages: number;
      totalRecords: number;
      hasMore: boolean;
    };
  };
}
```

**Example:**
```json
{
  "type": "SUCCESS",
  "requestId": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2025-09-05T14:30:05.234Z",
  "payload": {
    "data": [
      {"merchant_name": "Coffee Co", "redemption_volume": 1250, "revenue": 15000},
      {"merchant_name": "Book Store", "redemption_volume": 980, "revenue": 12500}
    ],
    "visualization": {
      "type": "chart",
      "config": {
        "type": "bar",
        "data": {
          "labels": ["Coffee Co", "Book Store"],
          "datasets": [{
            "label": "Redemption Volume",
            "data": [1250, 980],
            "backgroundColor": "#3B82F6"
          }]
        }
      }
    },
    "metadata": {
      "executionTime": 1234,
      "recordCount": 2,
      "queryGenerated": "SELECT merchant_name, SUM(redemption_count) as redemption_volume FROM...",
      "cacheHit": false,
      "dataSource": "postgres_pangea"
    }
  }
}
```

### 2. ERROR - Error Response

```typescript
interface ErrorMessage extends BaseMessage {
  type: "ERROR";
  requestId: string;
  error: {
    code: ErrorCode;
    message: string; // Human-readable error message
    details?: {
      originalQuery?: string;
      sqlError?: string;
      stackTrace?: string; // Only in development
      context?: any;
    };
    retryable: boolean;
    retryAfter?: number; // Seconds to wait before retry
    suggestions?: string[]; // Alternative query suggestions
  };
}
```

**Error Codes:**
```typescript
enum ErrorCode {
  // Query Processing
  INVALID_QUERY = "INVALID_QUERY",
  QUERY_TIMEOUT = "QUERY_TIMEOUT",
  QUERY_TOO_COMPLEX = "QUERY_TOO_COMPLEX",
  AMBIGUOUS_QUERY = "AMBIGUOUS_QUERY",
  UNSUPPORTED_OPERATION = "UNSUPPORTED_OPERATION",

  // Database
  DATABASE_CONNECTION_ERROR = "DATABASE_CONNECTION_ERROR",
  DATABASE_QUERY_ERROR = "DATABASE_QUERY_ERROR",
  TABLE_NOT_FOUND = "TABLE_NOT_FOUND",
  INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS",
  DATA_LIMIT_EXCEEDED = "DATA_LIMIT_EXCEEDED",

  // System
  RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED",
  INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR",
  SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE",
  RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND",

  // Authentication/Authorization
  UNAUTHORIZED = "UNAUTHORIZED",
  FORBIDDEN = "FORBIDDEN",
  SESSION_EXPIRED = "SESSION_EXPIRED",
  INVALID_TOKEN = "INVALID_TOKEN",

  // WebSocket
  CONNECTION_ERROR = "CONNECTION_ERROR",
  MESSAGE_TOO_LARGE = "MESSAGE_TOO_LARGE",
  INVALID_MESSAGE_FORMAT = "INVALID_MESSAGE_FORMAT"
}
```

**Example:**
```json
{
  "type": "ERROR",
  "requestId": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2025-09-05T14:30:02.123Z",
  "error": {
    "code": "QUERY_TOO_COMPLEX",
    "message": "The query would return too many records. Please add filters to narrow your search.",
    "details": {
      "originalQuery": "Show me all transactions",
      "context": {
        "estimatedRecords": 1000000,
        "maxAllowed": 10000
      }
    },
    "retryable": true,
    "suggestions": [
      "Add a time filter like 'this month' or 'last week'",
      "Specify a particular merchant or user segment",
      "Ask for summary statistics instead of raw data"
    ]
  }
}
```

### 3. STATUS_UPDATE - Progress Updates

```typescript
interface StatusUpdateMessage extends BaseMessage {
  type: "STATUS_UPDATE";
  requestId?: string; // Optional for broadcast updates
  status: ProcessingStatus;
  context: {
    stage: string; // Current processing stage
    progress: number; // 0-100 percentage
    message: string; // User-friendly status message
    estimatedTimeRemaining?: number; // Seconds
    currentTask?: string; // Specific task being performed
    stepsCompleted?: number;
    totalSteps?: number;
  };
}

enum ProcessingStatus {
  ANALYZING = "analyzing", // Parsing and understanding the query
  PLANNING = "planning", // Creating execution plan
  QUERYING = "querying", // Executing database queries
  PROCESSING = "processing", // Processing and transforming data
  GENERATING = "generating", // Creating visualizations
  COMPLETED = "completed", // Successfully finished
  FAILED = "failed" // Failed with error
}
```

**Example:**
```json
{
  "type": "STATUS_UPDATE",
  "requestId": "123e4567-e89b-12d3-a456-426614174000",
  "timestamp": "2025-09-05T14:30:01.500Z",
  "status": "analyzing",
  "context": {
    "stage": "Query Analysis",
    "progress": 25,
    "message": "Understanding your request about merchant redemption volumes...",
    "currentTask": "Identifying relevant data tables",
    "stepsCompleted": 1,
    "totalSteps": 4
  }
}
```

### 4. PONG - Heartbeat Response

```typescript
interface PongMessage extends BaseMessage {
  type: "PONG";
  payload?: {
    serverTime: string; // For latency calculation
    connectionInfo: {
      connectedSince: string; // ISO 8601
      messagesSent: number;
      messagesReceived: number;
    };
  };
}
```

### 5. BROADCAST - Real-time Updates

```typescript
interface BroadcastMessage extends BaseMessage {
  type: "BROADCAST";
  channel: string; // e.g., "dashboard_metrics", "alerts"
  payload: {
    eventType: string;
    data: any;
    metadata?: {
      severity?: "low" | "medium" | "high" | "critical";
      source?: string;
      affectedUsers?: string[];
    };
  };
}
```

## Visualization Configurations

### Chart Configuration
```typescript
interface ChartVisualization {
  type: "chart";
  config: {
    type: "bar" | "line" | "pie" | "doughnut" | "scatter" | "area" | "radar";
    data: {
      labels: string[];
      datasets: ChartDataset[];
    };
    options: {
      responsive: boolean;
      maintainAspectRatio?: boolean;
      plugins: {
        title?: {
          display: boolean;
          text: string;
          font?: {
            size: number;
            weight: string;
          };
        };
        legend?: {
          display: boolean;
          position: "top" | "bottom" | "left" | "right";
        };
        tooltip?: {
          enabled: boolean;
          callbacks?: any;
        };
      };
      scales?: {
        x?: ScaleConfiguration;
        y?: ScaleConfiguration;
      };
      interaction?: {
        mode: "index" | "dataset" | "point" | "nearest";
        intersect: boolean;
      };
    };
  };
}

interface ChartDataset {
  label: string;
  data: (number | { x: number; y: number })[];
  backgroundColor?: string | string[];
  borderColor?: string | string[];
  borderWidth?: number;
  tension?: number; // For line charts
  fill?: boolean;
}
```

### Table Configuration
```typescript
interface TableVisualization {
  type: "table";
  config: {
    columns: TableColumn[];
    data: Record<string, any>[];
    options: {
      sortable: boolean;
      searchable: boolean;
      pagination?: {
        enabled: boolean;
        pageSize: number;
        showSizeSelector: boolean;
        sizeSelectorOptions: number[];
      };
      styling?: {
        striped: boolean;
        bordered: boolean;
        hover: boolean;
        compact: boolean;
      };
    };
    formatting?: {
      currency?: {
        symbol: string;
        decimals: number;
      };
      date?: {
        format: string; // e.g., "YYYY-MM-DD"
      };
      number?: {
        decimals: number;
        thousandsSeparator: string;
      };
    };
  };
}

interface TableColumn {
  key: string; // Data field key
  label: string; // Display name
  type: "string" | "number" | "date" | "currency" | "percentage" | "boolean";
  sortable: boolean;
  searchable: boolean;
  width?: string; // CSS width
  align?: "left" | "center" | "right";
  format?: string; // Custom format string
  render?: string; // Custom render function name
}
```

### Markdown Configuration
```typescript
interface MarkdownVisualization {
  type: "markdown";
  config: {
    content: string;
    options: {
      sanitize: boolean;
      linkTarget: "_blank" | "_self";
      codeHighlighting: boolean;
      mathRendering: boolean;
      tableSupport: boolean;
    };
    styling?: {
      theme: "github" | "material" | "minimal";
      fontSize: string;
      maxWidth: string;
    };
  };
}
```

## Connection Management

### Connection Lifecycle

1. **Connection Establishment**
```json
{
  "type": "CONNECTION_ESTABLISHED",
  "timestamp": "2025-09-05T14:30:00.000Z",
  "payload": {
    "sessionId": "sess_123456",
    "serverInfo": {
      "version": "1.0.0",
      "capabilities": ["natural_language_query", "real_time_updates", "visualization"],
      "maxMessageSize": 1048576,
      "heartbeatInterval": 30
    },
    "userInfo": {
      "userId": "admin123",
      "permissions": ["query", "dashboard", "export"],
      "preferences": {
        "timeZone": "America/New_York",
        "currency": "USD"
      }
    }
  }
}
```

2. **Heartbeat Management**
- Client sends PING every 30 seconds
- Server responds with PONG
- Connection considered dead after 3 missed heartbeats
- Automatic reconnection with exponential backoff

3. **Graceful Disconnection**
```json
{
  "type": "DISCONNECT",
  "timestamp": "2025-09-05T15:30:00.000Z",
  "payload": {
    "reason": "server_shutdown" | "client_request" | "timeout" | "error",
    "message": "Server maintenance scheduled",
    "reconnectAfter": 300
  }
}
```

## Rate Limiting and Security

### Rate Limits
- **QUERY messages**: 10 per minute per user
- **DASHBOARD_METRICS**: 20 per minute per user
- **PING messages**: 2 per minute per connection
- **Connection attempts**: 5 per minute per IP

### Security Headers
All messages include security context:
```typescript
interface SecurityContext {
  userId: string;
  sessionId: string;
  permissions: string[];
  ipAddress?: string; // Server-side only
  userAgent?: string; // Server-side only
}
```

### Message Validation
- Maximum message size: 1MB
- Required field validation
- Type checking for all payloads
- SQL injection prevention for query parameters
- XSS protection for visualization content

## Edge Cases and Error Recovery

### Timeout Handling
- Default query timeout: 30 seconds
- Configurable per query
- Graceful timeout with partial results when possible

### Large Result Sets
- Automatic pagination for results > 1000 records
- Progressive loading for visualizations
- Option to export large datasets

### Connection Recovery
- Automatic reconnection with exponential backoff
- State recovery for pending requests
- Replay mechanism for missed messages during disconnection

### Malformed Messages
```json
{
  "type": "ERROR",
  "timestamp": "2025-09-05T14:30:00.000Z",
  "error": {
    "code": "INVALID_MESSAGE_FORMAT",
    "message": "Message does not conform to API specification",
    "details": {
      "receivedMessage": "...",
      "validationErrors": [
        "Missing required field: requestId",
        "Invalid timestamp format"
      ]
    },
    "retryable": false
  }
}
```

This comprehensive WebSocket API contract ensures robust, secure, and scalable real-time communication between the frontend and backend components of the RewardOps AI-powered admin dashboard.
