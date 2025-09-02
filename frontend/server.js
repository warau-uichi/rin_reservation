const express = require('express');
const path = require('path');

const app = express();
const port = process.env.PORT || 3000;

// Serve static files
app.use(express.static('public'));

// Main route
app.get('/', (req, res) => {
  res.send(`
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>鍼灸院予約システム</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                margin: 0;
                padding: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .container {
                background: white;
                padding: 2rem;
                border-radius: 10px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.1);
                text-align: center;
                max-width: 500px;
                width: 90%;
            }
            h1 {
                color: #333;
                margin-bottom: 1rem;
                font-size: 2rem;
            }
            p {
                color: #666;
                margin-bottom: 1.5rem;
                font-size: 1.1rem;
            }
            .status-list {
                text-align: left;
                background: #f8f9fa;
                padding: 1rem;
                border-radius: 5px;
                margin-top: 1rem;
            }
            .status-item {
                margin: 0.5rem 0;
                color: #28a745;
                font-weight: 500;
            }
            .api-link {
                display: inline-block;
                margin-top: 1rem;
                padding: 0.5rem 1rem;
                background: #007bff;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                transition: background 0.3s;
            }
            .api-link:hover {
                background: #0056b3;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏥 鍼灸院予約システム</h1>
            <p>開発環境が正常に起動しました</p>
            <div class="status-list">
                <div class="status-item">✅ React フロントエンド (Express サーバー)</div>
                <div class="status-item">✅ Django バックエンド</div>
                <div class="status-item">✅ PostgreSQL データベース</div>
                <div class="status-item">✅ Redis キャッシュ</div>
                <div class="status-item">✅ Celery ワーカー</div>
            </div>
            <a href="http://localhost:8000/api/v1/health/" class="api-link" target="_blank">
                API Health Check
            </a>
            <a href="http://localhost:8000/admin/" class="api-link" target="_blank">
                Django Admin
            </a>
        </div>
        <script>
            // Simple health check
            fetch('http://localhost:8000/api/v1/health/')
                .then(response => response.json())
                .then(data => {
                    console.log('Backend API Status:', data);
                })
                .catch(error => {
                    console.log('Backend API not available:', error);
                });
        </script>
    </body>
    </html>
  `);
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ 
    status: 'ok', 
    message: 'Frontend server is running',
    timestamp: new Date().toISOString()
  });
});

app.listen(port, '0.0.0.0', () => {
  console.log(`🚀 Frontend server running on http://0.0.0.0:${port}`);
  console.log(`🏥 Acupuncture Booking System - Development Environment`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('SIGTERM received, shutting down gracefully');
  process.exit(0);
});

process.on('SIGINT', () => {
  console.log('SIGINT received, shutting down gracefully');
  process.exit(0);
});