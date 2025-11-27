from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS 
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from googletrans import Translator
from langdetect import detect        
import hashlib
import time

load_dotenv()

app = Flask(__name__)
CORS(app)

# Store chains in memory so we don't have to re-process
pdf_chains = {}

# Make uploads folder if it doesn't exist
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF and translate if needed"""
    try:
        # Load PDF using PyPDF2
        reader = PdfReader(pdf_path)
        pages = [page.extract_text() for page in reader.pages]
        
        # Extract text from pages
        page_texts = [text for text in pages if text.strip()]
        
        if not page_texts:
            raise Exception("No text found in PDF")
        
        # Combine all pages
        full_text = " ".join(page_texts)
        
        # Detect language
        try:
            detected_lang = detect(full_text[:1000])  # Detect from first 1000 chars
            print(f"Detected language: {detected_lang}")
        except:
            detected_lang = "unknown"
        
        if detected_lang != "en":
            print("Translating to English...")
            translator = Translator()
            
            # Translate page by page
            translated_pages = []
            for page_text in page_texts:
                # Split into chunks
                max_chunk_size = 4000
                chunks = [page_text[i:i+max_chunk_size] for i in range(0, len(page_text), max_chunk_size)]
                
                translated_chunks = []
                for chunk in chunks:
                    try:
                        translated = translator.translate(chunk, dest='en')
                        translated_chunks.append(translated.text)
                    except:
                        # Fallback to original if translation fails
                        translated_chunks.append(chunk)
                
                translated_pages.append(" ".join(translated_chunks))
            
            full_text = " ".join(translated_pages)
            print("Translation complete")
            language_used = detected_lang
        else:
            print("Using English text")
            language_used = "en"
        
        return full_text, language_used, page_texts
        
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        raise e

def create_rag_chain(text):
    """Create the RAG chain from PDF text"""
    # Split text
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.create_documents([text])
    
    # Create embeddings and vector store
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(chunks, embeddings)
    
    # Create retriever
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 10})
    
    # Create LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)
    
    # Create prompt
    prompt = PromptTemplate(
        template="""
          You are a helpful assistant.
          Answer based on the provided PDF document context.
          For summary questions, use all the context provided to give a comprehensive answer.
          If the context is insufficient for specific details, just say you don't know those specific details.

          {context}
          Question: {question}
        """,
        input_variables = ['context', 'question']
    )
    
    def format_docs(retrieved_docs):
        context_text = "\n\n".join(doc.page_content for doc in retrieved_docs)
        return context_text
    
    # Create chain
    parallel_chain = RunnableParallel({
        'context': retriever | RunnableLambda(format_docs),
        'question': RunnablePassthrough()
    })
    
    parser = StrOutputParser()
    main_chain = parallel_chain | prompt | llm | parser
    
    return main_chain

@app.route('/api/upload-pdf', methods=['POST'])
def upload_pdf():
    """Upload and process PDF"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Generate unique ID for this PDF
        pdf_id = hashlib.md5(f"{file.filename}{time.time()}".encode()).hexdigest()
        
        # Save file
        file_path = os.path.join(UPLOAD_FOLDER, f"{pdf_id}.pdf")
        file.save(file_path)
        
        # Extract text
        text, language, page_texts = extract_text_from_pdf(file_path)
        
        # Create RAG chain
        chain = create_rag_chain(text)
        
        # Store in memory
        pdf_chains[pdf_id] = {
            'chain': chain,
            'filename': file.filename,
            'pages': len(page_texts)
        }
        
        return jsonify({
            'success': True,
            'pdfId': pdf_id,
            'filename': file.filename,
            'language': language,
            'pages': len(page_texts),
            'textLength': len(text),
            'message': 'PDF uploaded and processed successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ask-question', methods=['POST'])
def ask_question():
    """Answer question about the PDF"""
    try:
        data = request.json
        pdf_id = data.get('pdfId', '')
        question = data.get('question', '')
        
        if not pdf_id or not question:
            return jsonify({'error': 'PDF ID and question are required'}), 400
        
        # Check if PDF is loaded
        if pdf_id not in pdf_chains:
            return jsonify({'error': 'PDF not loaded. Please upload a PDF first.'}), 400
        
        # Get answer
        chain = pdf_chains[pdf_id]['chain']
        answer = chain.invoke(question)
        
        return jsonify({
            'success': True,
            'answer': answer
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)