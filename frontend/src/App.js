import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:5000/api';

function App() {
  const [videoUrl, setVideoUrl] = useState('');
  const [videoId, setVideoId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([]);
  const [loadingAnswer, setLoadingAnswer] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const handleLoadVideo = async () => {
    if (!videoUrl.trim()) {
      setError('Please enter a YouTube URL');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post(`${API_URL}/load-video`, {
        videoUrl: videoUrl
      });

      if (response.data.success) {
        setVideoId(response.data.videoId);
        setError('');
        setMessages([]);
        setSuccessMessage(`Video loaded successfully! ${response.data.cached ? '(Cached)' : ''}`);
        
        // Clear success message after 3 seconds
        setTimeout(() => {
          setSuccessMessage('');
        }, 3000);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to load video');
      setVideoId('');
    } finally {
      setLoading(false);
    }
  };

  const handleAskQuestion = async (e) => {
    e.preventDefault();
    
    if (!question.trim()) {
      return;
    }

    if (!videoId) {
      setError('Please load a video first');
      return;
    }

    // Add user message
    const userMessage = { role: 'user', content: question };
    setMessages(prev => [...prev, userMessage]);
    setQuestion('');
    setLoadingAnswer(true);
    setError('');

    try {
      const response = await axios.post(`${API_URL}/ask-question`, {
        videoId: videoId,
        question: question
      });

      if (response.data.success) {
        const assistantMessage = { role: 'assistant', content: response.data.answer };
        setMessages(prev => [...prev, assistantMessage]);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to get answer');
      const errorMessage = { 
        role: 'assistant', 
        content: 'Sorry, I encountered an error processing your question.' 
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoadingAnswer(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setError('');
  };

  const clearVideo = () => {
    setVideoId('');
    setVideoUrl('');
    setMessages([]);
    setError('');
    setSuccessMessage('');
    setQuestion('');
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>🎥 YouTube Video Q&A</h1>
          <p>Ask questions about any YouTube video using AI</p>
        </header>

        <div className="main-content">
          <div className="sidebar">
            <h2>Load Video</h2>
            <div className="input-group">
              <input
                type="text"
                placeholder="Enter YouTube URL..."
                value={videoUrl}
                onChange={(e) => setVideoUrl(e.target.value)}
                disabled={loading}
              />
              <button 
                onClick={handleLoadVideo} 
                disabled={loading}
                className="primary-btn"
              >
                {loading ? 'Loading...' : 'Load Video'}
              </button>
            </div>

            {successMessage && (
              <div className="success-message">
                {successMessage}
              </div>
            )}

            {videoId && (
              <div className="video-preview">
                <h3>Current Video</h3>
                <div className="video-container">
                  <iframe
                    width="100%"
                    height="200"
                    src={`https://www.youtube.com/embed/${videoId}`}
                    title="YouTube video player"
                    frameBorder="0"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                  ></iframe>
                </div>
                <p className="video-id">Video ID: {videoId}</p>
                <button 
                  onClick={clearVideo}
                  className="secondary-btn"
                  style={{ width: '100%', marginTop: '10px' }}
                >
                  Clear Video
                </button>
              </div>
            )}

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}
          </div>

          <div className="chat-area">
            {!videoId ? (
              <div className="welcome-message">
                <h2>Welcome! 👋</h2>
                <p>To get started:</p>
                <ol>
                  <li>Enter a YouTube URL in the sidebar</li>
                  <li>Click "Load Video" to process the transcript</li>
                  <li>Ask questions about the video content</li>
                </ol>
              </div>
            ) : (
              <>
                <div className="messages">
                  {messages.map((msg, idx) => (
                    <div key={idx} className={`message ${msg.role}`}>
                      <div className="message-content">
                        {msg.content}
                      </div>
                    </div>
                  ))}
                  {loadingAnswer && (
                    <div className="message assistant">
                      <div className="message-content loading">
                        <span className="dot"></span>
                        <span className="dot"></span>
                        <span className="dot"></span>
                      </div>
                    </div>
                  )}
                </div>

                <form onSubmit={handleAskQuestion} className="input-area">
                  <input
                    type="text"
                    placeholder="Ask a question about the video..."
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    disabled={loadingAnswer}
                  />
                  <button 
                    type="submit" 
                    disabled={loadingAnswer || !question.trim()}
                    className="primary-btn"
                  >
                    Send
                  </button>
                  {messages.length > 0 && (
                    <button 
                      type="button" 
                      onClick={clearChat}
                      className="secondary-btn"
                    >
                      Clear
                    </button>
                  )}
                </form>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
