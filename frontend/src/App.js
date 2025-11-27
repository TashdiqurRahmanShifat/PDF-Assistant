import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:5000/api';

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [pdfId, setPdfId] = useState('');
  const [pdfInfo, setPdfInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([]);
  const [loadingAnswer, setLoadingAnswer] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0]);
    setError('');
  };

  const handleUploadPDF = async () => {
    if (!selectedFile) {
      setError('Please select a PDF file');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API_URL}/upload-pdf`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      if (response.data.success) {
        setPdfId(response.data.pdfId);
        setPdfInfo({
          filename: response.data.filename,
          pages: response.data.pages,
          language: response.data.language
        });
        setError('');
        setMessages([]);
        setSuccessMessage('PDF uploaded and processed successfully!');
        
        // Clear success message after 3 seconds
        setTimeout(() => {
          setSuccessMessage('');
        }, 3000);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to upload PDF');
      setPdfId('');
      setPdfInfo(null);
    } finally {
      setLoading(false);
    }
  };

  const handleAskQuestion = async (e) => {
    e.preventDefault();
    
    if (!question.trim()) {
      return;
    }

    if (!pdfId) {
      setError('Please upload a PDF first');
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
        pdfId: pdfId,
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

  const clearPDF = () => {
    setPdfId('');
    setSelectedFile(null);
    setPdfInfo(null);
    setMessages([]);
    setError('');
    setSuccessMessage('');
    setQuestion('');
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>📄 PDF Document Q&A</h1>
          <p>Upload a PDF and ask questions about its content using AI</p>
        </header>

        <div className="main-content">
          <div className="sidebar">
            <h2>Upload PDF</h2>
            <div className="input-group">
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileChange}
                disabled={loading}
                style={{ marginBottom: '10px' }}
              />
              <button 
                onClick={handleUploadPDF} 
                disabled={loading || !selectedFile}
                className="primary-btn"
              >
                {loading ? 'Processing...' : 'Upload PDF'}
              </button>
            </div>

            {successMessage && (
              <div className="success-message">
                {successMessage}
              </div>
            )}

            {pdfInfo && (
              <div className="video-preview">
                <h3>Current PDF</h3>
                <div style={{ padding: '15px', backgroundColor: '#f5f5f5', borderRadius: '5px' }}>
                  <p style={{ margin: '5px 0' }}><strong>Filename:</strong> {pdfInfo.filename}</p>
                  <p style={{ margin: '5px 0' }}><strong>Pages:</strong> {pdfInfo.pages}</p>
                  <p style={{ margin: '5px 0' }}><strong>Language:</strong> {pdfInfo.language}</p>
                </div>
                <button 
                  onClick={clearPDF}
                  className="secondary-btn"
                  style={{ width: '100%', marginTop: '10px' }}
                >
                  Clear PDF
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
            {!pdfId ? (
              <div className="welcome-message">
                <h2>Welcome! 👋</h2>
                <p>To get started:</p>
                <ol>
                  <li>Select a PDF file from your computer</li>
                  <li>Click "Upload PDF" to process the document</li>
                  <li>Ask questions about the PDF content</li>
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
                    placeholder="Ask a question about the PDF..."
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
