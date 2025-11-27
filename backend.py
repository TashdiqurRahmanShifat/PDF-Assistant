from flask import Flask, request, jsonify
from flask_cors import CORS
import re
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS 
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from googletrans import Translator

load_dotenv()

app = Flask(__name__)
CORS(app)

# Store chains in memory so we don't have to re-process
video_chains = {}

def extract_video_id(url):
    """Extract video ID from various YouTube URL formats"""
    patterns = [
        r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
        r'(?:embed\/)([0-9A-Za-z_-]{11})',
        r'^([0-9A-Za-z_-]{11})$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1) # Return the video ID
    return None

def fetch_transcript(video_id):
    """Fetch transcript and translate if needed"""
    try:
        api = YouTubeTranscriptApi()
        
        # Try to fetch English transcript first
        try:
            transcript_list = api.fetch(video_id, ["en"])
            print("Using English transcript")
            language_used = "en"
        except:
            # If English not available, fetch any available transcript
            print("English transcript not available. Fetching available transcript...")
            
            # Try common language codes
            languages_to_try = ["hi", "es", "fr", "de", "pt", "ja", "ko", "zh-Hans", "zh-Hant", "ar", "ru"]
            transcript_list = None
            language_used = None
            
            for lang in languages_to_try:
                try:
                    transcript_list = api.fetch(video_id, [lang])
                    print(f"Found transcript in language: {lang}")
                    language_used = lang
                    break
                except:
                    continue
            
            if transcript_list is None:
                raise TranscriptsDisabled("No transcripts available in supported languages")
            
            # Translate to English
            print("Translating to English...")
            translator = Translator()
            
            # Batch translate
            batch_size = 50
            total = len(transcript_list)
            
            for i in range(0, total, batch_size):
                batch = transcript_list[i:i+batch_size]
                
                # Combine batch texts
                batch_texts = [chunk.text for chunk in batch]
                combined_text = " [SEP] ".join(batch_texts)
                
                try:
                    # Translate combined text
                    translated = translator.translate(combined_text, dest='en')
                    translated_texts = translated.text.split(" [SEP] ")
                    
                    # Assign back to chunks
                    for j, chunk in enumerate(batch):
                        if j < len(translated_texts):
                            chunk.text = translated_texts[j]
                except:
                    # Fallback to individual translation for this batch
                    for chunk in batch:
                        try:
                            translated = translator.translate(chunk.text, dest='en')
                            chunk.text = translated.text
                        except:
                            pass
            
            print("Translation complete")
        
        # Convert it into plain text
        transcript = " ".join(chunk.text for chunk in transcript_list)
        return transcript, language_used
        
    except Exception as e:
        print(f"Error fetching transcript: {e}")
        raise e

def create_rag_chain(transcript):
    """Create the RAG chain from transcript"""
    # Split text
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.create_documents([transcript])
    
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
          Answer based on the provided transcript context.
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

@app.route('/api/load-video', methods=['POST'])
def load_video():
    """Load video and process transcript"""
    try:
        data = request.json
        video_url = data.get('videoUrl', '')
        
        if not video_url:
            return jsonify({'error': 'Video URL is required'}), 400
        
        # Extract video ID
        video_id = extract_video_id(video_url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL or Video ID'}), 400
        
        # Check if already loaded
        if video_id in video_chains:
            return jsonify({
                'success': True,
                'videoId': video_id,
                'message': 'Video already loaded',
                'cached': True
            })
        
        # Fetch transcript
        transcript, language = fetch_transcript(video_id)
        
        # Create RAG chain
        chain = create_rag_chain(transcript)
        
        # Store in memory
        video_chains[video_id] = chain
        
        return jsonify({
            'success': True,
            'videoId': video_id,
            'language': language,
            'transcriptLength': len(transcript),
            'message': 'Video loaded successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ask-question', methods=['POST'])
def ask_question():
    """Answer question about the video"""
    try:
        data = request.json
        video_id = data.get('videoId', '')
        question = data.get('question', '')
        
        if not video_id or not question:
            return jsonify({'error': 'Video ID and question are required'}), 400
        
        # Check if video is loaded
        if video_id not in video_chains:
            return jsonify({'error': 'Video not loaded. Please load the video first.'}), 400
        
        # Get answer
        chain = video_chains[video_id]
        answer = chain.invoke(question)
        
        return jsonify({
            'success': True,
            'answer': answer
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)