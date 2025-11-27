# YouTube Video Q&A Application

An AI-powered application that allows you to ask questions about any YouTube video using RAG (Retrieval-Augmented Generation) with Google Gemini AI.

## Features

- 🎥 Load any YouTube video by URL
- 🌍 Automatic translation of non-English transcripts to English
- 💬 Ask questions about video content using natural language
- 🔄 Real-time question answering with AI
- 📝 Chat history for each video session
- ⚡ Fast batch translation for better performance
- 💾 Video caching for faster repeated access

## Tech Stack

### Backend
- **Python 3.11**
- **Flask** - REST API server
- **LangChain** - RAG framework
- **Google Gemini AI** - LLM for question answering
- **FAISS** - Vector database for semantic search
- **HuggingFace Embeddings** - Text embeddings
- **YouTube Transcript API** - Fetch video transcripts
- **Google Translate** - Translate non-English content

### Frontend
- **React 18** - User interface
- **Axios** - HTTP client
- **CSS3** - Styling

## Prerequisites

- Python 3.11 or higher
- Node.js 14 or higher
- Google API Key (Gemini AI)

## Installation

### 1. Clone the Repository

```bash
cd C:\Users\asus\Desktop\RAG
```

### 2. Set Up Backend

#### Create Virtual Environment

```bash
python -m venv venv
```

#### Activate Virtual Environment

```bash
venv\Scripts\Activate
```

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

#### Configure Environment Variables

Create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

Replace `your_google_api_key_here` with your actual Google API key.

### 3. Set Up Frontend

#### Navigate to Frontend Directory

```bash
cd frontend
```

#### Install Node Dependencies

```bash
npm install
```

#### Return to Root Directory

```bash
cd ..
```

## Running the Application

### Step 1: Start Backend Server

Open a terminal in the project root directory and run:

```bash
# Activate virtual environment
venv\Scripts\Activate

# Start Flask backend
python backend.py
```

The backend server will start on `http://localhost:5000`

### Step 2: Start Frontend Development Server

Open a **new terminal** in the project root directory and run:

```bash
# Navigate to frontend directory
cd frontend

# Start React development server
npm start
```

The frontend will open automatically at `http://localhost:3000`


## Project Structure

```
RAG/
├── backend.py              # Flask API server
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (API keys)
├── venv/                   # Python virtual environment
├── frontend/               # React application
│   ├── src/
│   │   ├── App.js         # Main React component
│   │   ├── App.css        # Application styles
│   │   └── index.js       # React entry point
│   ├── public/
│   │   └── index.html     # HTML template
│   └── package.json       # Node dependencies
└── README.md              # This file
```

## Features Explanation

### Translation Support
- Automatically detects non-English transcripts
- Translates content to English using Google Translate
- Batch translation (50 chunks at a time) for better performance
- Supports languages: Hindi, Spanish, French, German, Portuguese, Japanese, Korean, Chinese, Arabic, Russian

### RAG Pipeline
1. **Text Splitting**: Video transcript is split into 1000-character chunks with 200-character overlap
2. **Embeddings**: Uses HuggingFace `sentence-transformers/all-MiniLM-L6-v2` model
3. **Vector Store**: FAISS for efficient similarity search
4. **Retrieval**: Top 10 most relevant chunks retrieved for each question
5. **Generation**: Google Gemini AI generates answers based on retrieved context