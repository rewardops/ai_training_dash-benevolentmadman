# Sequence Diagrams
## RewardOps AI Analytics Platform

This document contains detailed sequence diagrams for all major user flows and system interactions in the RewardOps AI-powered admin dashboard.

## 1. User Query Processing Flow

### Complete Natural Language Query Processing

```mermaid
sequenceDiagram
    participant User as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Auth as Auth Service
    participant Agent as ReAct Agent
    participant LLM as LLM Service
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant Cache as Redis Cache
    participant Viz as Visualization Service

    Note over User: User enters query
    User->>UI: Types "Show top 10 merchants by redemption volume this month"

    Note over UI: Input validation
    UI->>UI: Validate input length & format
    UI->>WS: Send QUERY message with requestId

    Note over WS: Authentication check
    WS->>Auth: Validate session token
    Auth-->>WS: Return user permissions

    Note over WS: Rate limiting
    WS->>WS: Check rate limits (10 queries/min)
    WS->>UI: Send STATUS_UPDATE (Received)
    UI->>User: Show "Processing your request..."

    Note over Agent: Query Analysis Phase
    WS->>Agent: Forward validated query
    Agent->>LLM: Analyze query intent & extract entities
    Note over LLM: Intent: aggregation<br/>Entity: merchants<br/>Metric: redemption_volume<br/>Time: current_month<br/>Limit: 10
    LLM-->>Agent: Return structured query analysis

    Agent->>WS: Send STATUS_UPDATE (Analyzing - 20%)
    WS->>UI: Forward status update
    UI->>User: Update progress "Understanding your request..."

    Note over Agent: Schema Discovery
    Agent->>MCP: Request schema for merchants & redemptions
    MCP->>DB: DESCRIBE TABLE merchants, redemptions
    DB-->>MCP: Return table schemas
    MCP-->>Agent: Return schema metadata

    Note over Agent: SQL Generation
    Agent->>LLM: Generate SQL with schema context
    Note over LLM: Generate:<br/>SELECT m.name, SUM(r.volume)<br/>FROM merchants m<br/>JOIN redemptions r<br/>WHERE MONTH(r.date) = MONTH(NOW())<br/>GROUP BY m.id<br/>ORDER BY SUM(r.volume) DESC<br/>LIMIT 10
    LLM-->>Agent: Return optimized SQL query

    Agent->>WS: Send STATUS_UPDATE (Planning - 40%)
    WS->>UI: Forward status update
    UI->>User: Update progress "Planning data retrieval..."

    Note over Agent: Cache Check
    Agent->>Cache: Check for cached results (query hash)
    Cache-->>Agent: Cache miss

    Note over Agent: Database Query Execution
    Agent->>WS: Send STATUS_UPDATE (Querying - 60%)
    WS->>UI: Forward status update
    UI->>User: Update progress "Retrieving data..."

    Agent->>MCP: Execute generated SQL
    MCP->>DB: Execute query with timeout (30s)
    DB-->>MCP: Return result set (10 rows)
    MCP-->>Agent: Return query results

    Note over Agent: Data Validation
    Agent->>Agent: Validate result format & completeness

    Note over Agent: Visualization Generation
    Agent->>WS: Send STATUS_UPDATE (Generating - 80%)
    WS->>UI: Forward status update
    UI->>User: Update progress "Creating visualization..."

    Agent->>Viz: Generate Chart.js config for bar chart
    Viz-->>Agent: Return chart configuration

    Note over Agent: Cache Results
    Agent->>Cache: Store results with TTL (5 minutes)

    Note over Agent: Response Preparation
    Agent->>WS: Send SUCCESS with data & visualization
    WS->>UI: Forward complete response

    Note over UI: Render Results
    UI->>UI: Render interactive bar chart
    UI->>UI: Display data table below chart
    UI->>User: Show results with options to export/share

    Note over User: User interaction
    User->>UI: Hover over chart bars
    UI->>User: Show detailed tooltips
```

## 2. Error Handling and Recovery Flow

### Comprehensive Error Handling

```mermaid
sequenceDiagram
    participant User as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant LLM as LLM Service
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant Log as Logging Service

    User->>UI: Enter ambiguous query "show me everything"
    UI->>WS: Send QUERY message
    WS->>Agent: Forward query

    Note over Agent: Initial Processing
    Agent->>LLM: Analyze vague query
    LLM-->>Agent: Return ambiguous intent analysis

    Agent->>Agent: Detect ambiguity (confidence < 0.6)
    Agent->>WS: Send STATUS_UPDATE (Analyzing - needs clarification)
    WS->>UI: Forward status
    UI->>User: Show "Your query is quite broad..."

    Note over Agent: Attempt Refinement
    Agent->>LLM: Generate clarifying questions
    LLM-->>Agent: Return suggestions

    Agent->>WS: Send ERROR with suggestions
    WS->>UI: Forward error with suggestions
    UI->>User: Show helpful suggestions:<br/>• "Show me merchant performance"<br/>• "Display user activity metrics"<br/>• "View recent transactions"

    Note over User: User refines query
    User->>UI: Click suggestion "Show me merchant performance"
    UI->>WS: Send refined QUERY
    WS->>Agent: Process refined query

    Agent->>LLM: Analyze refined query
    LLM-->>Agent: Return clear intent
    Agent->>MCP: Generate and execute SQL

    Note over DB: Database Error Scenario
    MCP->>DB: Execute query
    DB-->>MCP: Return SQL error (timeout)
    MCP-->>Agent: Return database error

    Note over Agent: Error Analysis
    Agent->>Agent: Analyze error type (timeout)
    Agent->>Log: Log error details

    Note over Agent: Recovery Attempt
    Agent->>LLM: Generate simpler alternative query
    LLM-->>Agent: Return optimized query

    Agent->>WS: Send STATUS_UPDATE (Retrying with optimized approach)
    WS->>UI: Forward status
    UI->>User: Show "Optimizing query for better performance..."

    Agent->>MCP: Execute simplified query
    MCP->>DB: Execute optimized query
    DB-->>MCP: Return successful results
    MCP-->>Agent: Return data

    Agent->>WS: Send SUCCESS with results
    WS->>UI: Forward success
    UI->>User: Display results with note about optimization
```

## 3. Real-time Dashboard Updates

### Live Metrics Dashboard Flow

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Sched as Scheduler Service
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant Cache as Redis Cache

    Note over Admin: Dashboard page load
    Admin->>UI: Navigate to dashboard

    Note over UI: WebSocket connection
    UI->>WS: Connect WebSocket
    WS->>UI: Send CONNECTION_ESTABLISHED

    Note over UI: Subscribe to updates
    UI->>WS: Send SUBSCRIBE to "dashboard_metrics"
    WS->>Sched: Register subscription

    Note over UI: Initial data request
    UI->>WS: Send DASHBOARD_METRICS request
    WS->>Agent: Process metrics request

    Agent->>Cache: Check cached metrics
    Cache-->>Agent: Partial cache hit (some metrics expired)

    Agent->>MCP: Query missing metrics
    MCP->>DB: Execute metrics queries
    DB-->>MCP: Return fresh data
    MCP-->>Agent: Return metrics

    Agent->>Cache: Update cache with fresh data
    Agent->>WS: Send SUCCESS with complete metrics
    WS->>UI: Forward metrics data
    UI->>Admin: Display dashboard with live metrics

    Note over Sched: Scheduled Updates (Every 30 seconds)
    loop Every 30 seconds
        Sched->>Agent: Trigger metrics refresh
        Agent->>MCP: Query updated metrics
        MCP->>DB: Execute optimized queries
        DB-->>MCP: Return latest data
        MCP-->>Agent: Return updated metrics

        Agent->>Agent: Compare with previous values
        Agent->>Cache: Update cache

        Note over Agent: Only send if changed
        alt Metrics have changed
            Agent->>WS: Send BROADCAST with updates
            WS->>UI: Forward updates to all subscribers
            UI->>Admin: Smoothly update charts/numbers
        else No significant changes
            Agent->>Agent: Skip broadcast
        end
    end

    Note over Admin: User interaction
    Admin->>UI: Filter by time range
    UI->>WS: Send DASHBOARD_METRICS with filters
    WS->>Agent: Process filtered request
    Agent->>MCP: Execute filtered queries
    MCP->>DB: Query with date filters
    DB-->>MCP: Return filtered results
    MCP-->>Agent: Return data
    Agent->>WS: Send SUCCESS with filtered metrics
    WS->>UI: Forward filtered data
    UI->>Admin: Update dashboard with filtered view
```

## 4. WebSocket Connection Management

### Connection Lifecycle and Health Management

```mermaid
sequenceDiagram
    participant Client as React Client
    participant WS as WebSocket Handler
    participant Auth as Auth Service
    participant Session as Session Manager
    participant Health as Health Monitor

    Note over Client: Initial connection
    Client->>WS: WebSocket connection request
    WS->>Auth: Validate connection token
    Auth-->>WS: Return user context

    WS->>Session: Create session
    Session-->>WS: Return sessionId

    WS->>Client: Send CONNECTION_ESTABLISHED
    WS->>Health: Register connection for monitoring

    Note over Health: Health monitoring starts
    Health->>Health: Start heartbeat timer (30s interval)

    Note over Client: Normal operation
    loop Every 30 seconds
        Health->>WS: Trigger heartbeat
        WS->>Client: Send PING
        Client-->>WS: Send PONG
        WS->>Health: Report healthy connection
    end

    Note over Client: Network interruption scenario
    Health->>WS: Trigger heartbeat
    WS->>Client: Send PING
    Note over Client: No response (network issue)

    Health->>Health: Wait for timeout (10s)
    Health->>WS: Mark connection as stale

    Note over WS: Connection cleanup
    WS->>Session: Mark session as disconnected
    WS->>WS: Stop message processing

    Note over Client: Client-side reconnection
    Client->>Client: Detect connection loss
    Client->>Client: Start exponential backoff (1s, 2s, 4s, 8s, 16s, 30s max)

    loop Reconnection attempts
        Client->>WS: Attempt reconnection
        alt Successful
            WS->>Auth: Re-validate token
            Auth-->>WS: Return user context
            WS->>Session: Restore/create session
            WS->>Client: Send CONNECTION_ESTABLISHED
            Client->>Client: Reset backoff timer
            Client->>WS: Send any queued messages
        else Failed
            Client->>Client: Increase backoff delay
            Client->>Client: Wait before retry
        end
    end

    Note over Client: Graceful disconnection
    Client->>WS: Send DISCONNECT message
    WS->>Session: Clean up session
    WS->>Health: Unregister connection
    WS->>Client: Send acknowledgment
    WS->>WS: Close connection
```

## 5. Multi-User Collaboration Flow

### Real-time Collaboration and Conflict Resolution

```mermaid
sequenceDiagram
    participant User1 as Admin User 1
    participant User2 as Admin User 2
    participant UI1 as React Client 1
    participant UI2 as React Client 2
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant Queue as Query Queue

    Note over User1, User2: Both users connected to dashboard

    Note over User1: User 1 starts query
    User1->>UI1: Enter query "Monthly revenue trends"
    UI1->>WS: Send QUERY (requestId: req1)
    WS->>Agent: Process query req1

    Note over User2: User 2 starts similar query
    User2->>UI2: Enter query "Revenue by month"
    UI2->>WS: Send QUERY (requestId: req2)
    WS->>Queue: Check for similar pending queries

    Note over Queue: Detect similar queries
    Queue->>Queue: Compare queries (similarity > 80%)
    Queue->>WS: Suggest query consolidation

    WS->>UI2: Send STATUS_UPDATE (Similar query in progress)
    UI2->>User2: Show "Similar analysis in progress, you'll get results shortly"

    Note over Agent: Process original query
    Agent->>MCP: Execute query for req1
    MCP->>DB: Execute SQL
    DB-->>MCP: Return results
    MCP-->>Agent: Return data

    Note over Agent: Generate results for both users
    Agent->>WS: Send SUCCESS for req1
    Agent->>WS: Send SUCCESS for req2 (same data, different format)

    WS->>UI1: Forward results to User 1
    WS->>UI2: Forward results to User 2

    UI1->>User1: Display bar chart visualization
    UI2->>User2: Display line chart visualization (preference-based)

    Note over User1: User 1 applies filter
    User1->>UI1: Filter by specific merchant category
    UI1->>WS: Send QUERY with filter
    WS->>Agent: Process filtered query

    Agent->>WS: Send SUCCESS with filtered data
    WS->>UI1: Forward to User 1
    WS->>UI2: Send BROADCAST (optional sharing)

    UI2->>User2: Show notification: "User 1 created filtered view - View?"

    Note over User2: User 2 chooses to view
    User2->>UI2: Click "View filtered results"
    UI2->>UI2: Display User 1's filtered view

    Note over User1, User2: Collaborative insights
    UI1->>UI1: User 1 adds annotation to chart
    UI1->>WS: Send BROADCAST with annotation
    WS->>UI2: Forward annotation
    UI2->>User2: Show annotation on chart
```

## 6. Data Export and Sharing Flow

### Export and Share Functionality

```mermaid
sequenceDiagram
    participant User as Admin User
    participant UI as React Frontend
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant Export as Export Service
    participant Storage as File Storage
    participant Email as Email Service
    participant MCP as MCP Client
    participant DB as PostgreSQL

    Note over User: User wants to export results
    User->>UI: Click "Export" on chart results
    UI->>UI: Show export options (CSV, Excel, PDF, PNG)

    Note over User: Select export format
    User->>UI: Select "Excel with Chart"
    UI->>WS: Send EXPORT_REQUEST message

    WS->>Agent: Process export request
    Agent->>WS: Send STATUS_UPDATE (Preparing export)
    WS->>UI: Forward status
    UI->>User: Show "Preparing your export..."

    Note over Agent: Generate export
    Agent->>Export: Generate Excel file with chart
    Agent->>MCP: Re-query for fresh data (if needed)
    MCP->>DB: Execute query
    DB-->>MCP: Return latest data
    MCP-->>Agent: Return data

    Export->>Export: Create Excel workbook
    Export->>Export: Insert data table
    Export->>Export: Insert chart image
    Export->>Export: Add metadata sheet
    Export-->>Agent: Return file buffer

    Agent->>Storage: Save file with expiration (24h)
    Storage-->>Agent: Return download URL

    Agent->>WS: Send SUCCESS with download link
    WS->>UI: Forward download link
    UI->>User: Show download button + share options

    Note over User: User chooses to share
    User->>UI: Click "Share via email"
    UI->>UI: Show email sharing form
    User->>UI: Enter recipient emails + message

    UI->>WS: Send SHARE_REQUEST message
    WS->>Agent: Process share request

    Agent->>Email: Send email with download link
    Email->>Email: Generate email with:
    Note over Email: - Link to download<br/>- Query description<br/>- Expiration notice<br/>- Sender information

    Email-->>Agent: Return delivery status
    Agent->>WS: Send SUCCESS (Email sent)
    WS->>UI: Forward confirmation
    UI->>User: Show "Export shared successfully"

    Note over Storage: Auto-cleanup
    Storage->>Storage: Schedule file deletion (24h timer)
```

## 7. System Health and Monitoring Flow

### Comprehensive System Monitoring

```mermaid
sequenceDiagram
    participant Monitor as Health Monitor
    participant WS as WebSocket Handler
    participant Agent as ReAct Agent
    participant MCP as MCP Client
    participant DB as PostgreSQL
    participant Cache as Redis Cache
    participant Metrics as Metrics Collector
    participant Alert as Alert Service
    participant Admin as System Admin

    Note over Monitor: Periodic health checks (every 60s)
    loop Every 60 seconds
        Monitor->>WS: Check WebSocket server health
        WS-->>Monitor: Return connection count + latency

        Monitor->>Agent: Check agent response time
        Agent-->>Monitor: Return processing queue size

        Monitor->>MCP: Check database connectivity
        MCP->>DB: Execute health check query
        DB-->>MCP: Return query response time
        MCP-->>Monitor: Return DB health status

        Monitor->>Cache: Check cache connectivity
        Cache-->>Monitor: Return cache hit rate + memory usage

        Monitor->>Metrics: Aggregate health metrics
        Metrics->>Metrics: Calculate system health score

        Note over Metrics: Evaluate thresholds
        alt Health score < 70%
            Metrics->>Alert: Trigger health alert
            Alert->>Admin: Send notification (Slack/Email)
            Alert->>WS: Send BROADCAST to all connected users
            WS->>UI: Show system status warning
        else Query response time > 10s
            Metrics->>Alert: Trigger performance alert
            Alert->>Admin: Send performance degradation notice
        else Database connection issues
            Metrics->>Alert: Trigger critical alert
            Alert->>Admin: Send immediate alert
            Alert->>WS: Send BROADCAST (Service degraded)
        else All systems healthy
            Metrics->>Metrics: Log healthy status
        end
    end

    Note over Monitor: Error tracking
    Agent->>Monitor: Report query failure
    Monitor->>Metrics: Increment error counter

    Metrics->>Metrics: Check error rate (last 5 minutes)
    alt Error rate > 10%
        Metrics->>Alert: Trigger error rate alert
        Alert->>Admin: Send error spike notification
    end

    Note over Monitor: Performance tracking
    Agent->>Monitor: Report query completion (3.2s)
    Monitor->>Metrics: Log query performance

    Metrics->>Metrics: Calculate moving average
    alt Average response time > 5s
        Metrics->>Alert: Trigger performance degradation
        Alert->>WS: Send BROADCAST (Performance notice)
    end

    Note over Admin: Admin response
    Admin->>Monitor: Check detailed metrics
    Monitor-->>Admin: Return comprehensive health report
    Admin->>Agent: Scale up processing capacity
    Agent->>Agent: Start additional worker processes
```

This comprehensive set of sequence diagrams covers all major flows and edge cases in the RewardOps AI analytics platform, providing a clear blueprint for implementation and testing.
