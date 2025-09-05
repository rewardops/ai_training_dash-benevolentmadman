const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

class VSCodeCopilotBridge {
    constructor() {
        this.tempDir = '/tmp/copilot-bridge';
        this.ensureTempDir();
        this.startServer();
    }

    ensureTempDir() {
        if (!fs.existsSync(this.tempDir)) {
            fs.mkdirSync(this.tempDir, { recursive: true });
        }
    }

    async startServer() {
        const server = http.createServer(async (req, res) => {
            // Enable CORS
            res.setHeader('Access-Control-Allow-Origin', '*');
            res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
            res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

            if (req.method === 'OPTIONS') {
                res.writeHead(200);
                res.end();
                return;
            }

            if (req.method === 'POST' && req.url === '/copilot/analyze-intent') {
                await this.handleIntentAnalysis(req, res);
            } else if (req.method === 'POST' && req.url === '/copilot/generate-sql') {
                await this.handleSQLGeneration(req, res);
            } else {
                res.writeHead(404);
                res.end('Not found');
            }
        });

        server.listen(3001, () => {
            console.log('VS Code Copilot Bridge server listening on port 3001');
            console.log('Bridge is ready to handle requests from Python backend');
        });
    }

    async handleIntentAnalysis(req, res) {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });

        req.on('end', async () => {
            try {
                const data = JSON.parse(body);
                const query = data.query || '';

                console.log('Analyzing intent for query:', query);

                const result = await this.analyzeIntentWithCopilot(query);

                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    type: "intent_analyzed",
                    data: {
                        intent: result.intent,
                        confidence: result.confidence,
                        entities: result.entities,
                        source: "github-copilot-bridge"
                    }
                }));
            } catch (error) {
                console.error('Error analyzing intent:', error);
                res.writeHead(500, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    type: "error",
                    message: error.message
                }));
            }
        });
    }

    async handleSQLGeneration(req, res) {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });

        req.on('end', async () => {
            try {
                const data = JSON.parse(body);
                const query = data.query || '';
                const context = data.context || {};

                console.log('Generating SQL for query:', query);

                const result = await this.generateSQLWithCopilot(query, context);

                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    type: "sql_generated",
                    data: {
                        sql: result.sql,
                        explanation: result.explanation,
                        source: "github-copilot-bridge"
                    }
                }));
            } catch (error) {
                console.error('Error generating SQL:', error);
                res.writeHead(500, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    type: "error",
                    message: error.message
                }));
            }
        });
    }

    async analyzeIntentWithCopilot(query) {
        // For now, use intelligent analysis based on query patterns
        // In the future, this could integrate with VS Code's Copilot API when available

        const queryLower = query.toLowerCase();
        let intent = 'general_query';
        let entities = [];

        if (queryLower.includes('merchant') || queryLower.includes('seller')) {
            intent = 'merchant_performance';
            entities = ['merchant'];
        } else if (queryLower.includes('order') || queryLower.includes('sales')) {
            intent = 'order_analysis';
            entities = ['order'];
        } else if (queryLower.includes('supplier') || queryLower.includes('inventory')) {
            intent = 'supplier_analysis';
            entities = ['supplier'];
        } else if (queryLower.includes('time') || queryLower.includes('trend')) {
            intent = 'time_series';
            entities = ['time'];
        } else if (queryLower.includes('compare') || queryLower.includes('vs')) {
            intent = 'comparison';
            entities = ['comparison'];
        } else if (queryLower.includes('affiliate')) {
            intent = 'affiliate_analysis';
            entities = ['affiliate'];
        }

        console.log(`Copilot Bridge analyzed intent: ${intent} for query: "${query}"`);

        return {
            intent: intent,
            confidence: 0.9,
            entities: entities
        };
    }

    async generateSQLWithCopilot(query, context) {
        // Intelligent SQL generation based on intent and query
        const intent = context.intent || 'general_query';

        let sql = '';
        let explanation = '';

        switch (intent) {
            case 'merchant_performance':
                sql = `SELECT m.name, SUM(o.total_amount) as total_revenue, COUNT(o.id) as order_count
FROM merchants m
JOIN orders o ON m.id = o.merchant_id
WHERE o.created_at >= NOW() - INTERVAL '30 days'
GROUP BY m.id, m.name
ORDER BY total_revenue DESC
LIMIT 10;`;
                explanation = 'Top performing merchants by revenue in the last 30 days';
                break;

            case 'order_analysis':
                sql = `SELECT DATE_TRUNC('day', created_at) as order_date,
       COUNT(*) as order_count,
       SUM(total_amount) as daily_revenue
FROM orders
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY order_date
ORDER BY order_date;`;
                explanation = 'Daily order count and revenue trends for the last 30 days';
                break;

            case 'supplier_analysis':
                sql = `SELECT s.name, COUNT(oi.id) as items_sold, SUM(oi.quantity) as total_quantity
FROM suppliers s
JOIN order_items oi ON s.id = oi.supplier_id
JOIN orders o ON oi.order_id = o.id
WHERE o.created_at >= NOW() - INTERVAL '30 days'
GROUP BY s.id, s.name
ORDER BY items_sold DESC;`;
                explanation = 'Supplier performance by items sold in the last 30 days';
                break;

            case 'time_series':
                sql = `SELECT DATE_TRUNC('week', created_at) as week,
       COUNT(*) as order_count,
       AVG(total_amount) as avg_order_value
FROM orders
WHERE created_at >= NOW() - INTERVAL '90 days'
GROUP BY week
ORDER BY week;`;
                explanation = 'Weekly order trends and average order value over 90 days';
                break;

            case 'affiliate_analysis':
                sql = `SELECT
    CASE WHEN affiliate_id IS NOT NULL THEN 'Affiliate' ELSE 'Standard' END as order_type,
    COUNT(*) as order_count,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_order_value
FROM orders
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY (affiliate_id IS NOT NULL);`;
                explanation = 'Comparison of affiliate vs standard orders';
                break;

            default:
                sql = 'SELECT COUNT(*) as total_orders, SUM(total_amount) as total_revenue FROM orders;';
                explanation = 'Basic order statistics';
        }

        console.log(`Copilot Bridge generated SQL for ${intent}: ${explanation}`);

        return {
            sql: sql,
            explanation: explanation
        };
    }
}

// Start the bridge
console.log('Starting VS Code Copilot Bridge...');
new VSCodeCopilotBridge();
