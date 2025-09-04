import React, { useEffect, useState } from 'react';
import './App.css';
import { apiService } from './services/api';

function App() {
  const [apiStatus, setApiStatus] = useState<string>('checking...');

  useEffect(() => {
    // Health check for backend API
    apiService.healthCheck()
      .then((data) => {
        setApiStatus(data.status === 'ok' ? '✅ Connected' : '❌ Error');
      })
      .catch(() => {
        setApiStatus('❌ Disconnected');
      });
  }, []);

  return (
    <div className="App">
      <header className="App-header">
        <h1>🏥 鍼灸院予約システム</h1>
        <p>React TypeScript + Django REST Framework</p>
        <div style={{ textAlign: 'left', marginTop: '20px' }}>
          <p>✅ React TypeScript フロントエンド</p>
          <p>✅ Django REST Framework バックエンド</p>
          <p>✅ PostgreSQL データベース</p>
          <p>✅ Redis キャッシュ</p>
          <p>✅ Celery ワーカー</p>
          <p>Backend API: {apiStatus}</p>
        </div>
        <div style={{ marginTop: '20px' }}>
          <a 
            href="/api/docs/" 
            target="_blank" 
            rel="noopener noreferrer"
            style={{ 
              color: '#61dafb', 
              textDecoration: 'none',
              marginRight: '20px'
            }}
          >
            📚 API Documentation
          </a>
          <a 
            href="/admin/" 
            target="_blank" 
            rel="noopener noreferrer"
            style={{ 
              color: '#61dafb', 
              textDecoration: 'none'
            }}
          >
            ⚙️ Django Admin
          </a>
        </div>
      </header>
    </div>
  );
}

export default App;