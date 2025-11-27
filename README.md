# PDF Document Q&A Application

An AI-powered application that allows you to upload PDF documents and ask questions about their content using RAG (Retrieval-Augmented Generation) with Google Gemini AI.

## Features

- 📄 Upload and process PDF documents
- 🌍 Automatic language detection and translation to English
- 💬 Ask questions about PDF content using natural language
- 🔄 Real-time question answering with AI
- 📝 Chat history for each document session
- ⚡ Page-by-page processing for accurate context
- 💾 Document caching in memory for fast access
- 🗑️ Clear PDF functionality to free up resources

## Tech Stack

### Backend
- **Python 3.11**
- **Flask** - REST API server
- **LangChain** - RAG framework
- **Google Gemini AI** - LLM for question answering
- **FAISS** - Vector database for semantic search
- **HuggingFace Embeddings** - Text embeddings
- **PyPDF2** - PDF text extraction
- **Google Translate** - Translate non-English content
- **langdetect** - Automatic language detection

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
├── uploads/                # Uploaded PDF storage (auto-created)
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
- Automatically detects PDF language using `langdetect`
- Translates non-English content to English using Google Translate
- Page-by-page translation with 4000-character chunk support
- Supports all languages detectable by langdetect 

### RAG Pipeline
1. **PDF Processing**: Each page is extracted as a separate text document
2. **Text Splitting**: Content is split into 1000-character chunks with 200-character overlap
3. **Embeddings**: Uses HuggingFace `sentence-transformers/all-MiniLM-L6-v2` model
4. **Vector Store**: FAISS for efficient similarity search
5. **Retrieval**: Top 10 most relevant chunks retrieved for each question
6. **Generation**: Google Gemini AI generates answers based on retrieved context