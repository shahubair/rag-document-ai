import os
import shutil
from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# LangChain Imports
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# Load API keys from .env file
load_dotenv()

app = FastAPI(title="Document Intelligence RAG API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allows any frontend to connect
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables to hold our RAG pipeline in memory
vector_store = None
qa_chain = None

# Define the expected JSON format for incoming requests
class QueryRequest(BaseModel):
    question: str

@app.on_event("startup")
def initialize_rag():
    """This runs once when the server starts. It loads the PDF, chunks it, and builds the FAISS index."""
    global vector_store, qa_chain
    
    print("🚀 Initializing Models...")
    # 1. Initialize the LLM (Groq is incredibly fast) and Embedding Model
    llm = ChatGroq(model="llama-3.1-8b-instant") 
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    print("📄 Loading and chunking sample.pdf...")
    try:
        # 2. Load the PDF
        loader = PyPDFLoader("sample.pdf")
        docs = loader.load()
        
        # 3. Chunk the text (Crucial interview talking point!)
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(docs)
        
        # 4. Create the FAISS Vector Database
        print("🧠 Building FAISS Vector Store...")
        vector_store = FAISS.from_documents(splits, embeddings)
    except Exception as e:
        print(f"⚠️ Error loading PDF: {e}. Please make sure 'sample.pdf' is in the folder!")
        return

    # 5. Build the Retrieval Chain
    retriever = vector_store.as_retriever(search_kwargs={"k": 3}) # Retrieve top 3 chunks
    
    system_prompt = (
        "You are an intelligent document assistant. Use the following pieces of "
        "retrieved context to answer the question. If the answer is not in the "
        "context, say 'I cannot find the answer in the provided document.'\n\n"
        "Context: {context}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])
    
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    qa_chain = create_retrieval_chain(retriever, question_answer_chain)
    print("✅ RAG Pipeline Ready!")
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Accepts a PDF from the frontend, saves it, and rebuilds the vector database."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")
    
    # Save the incoming file, overwriting the old sample.pdf
    with open("sample.pdf", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Re-run the chunking and embedding process on the new file!
    print(f"📥 Received new file: {file.filename}. Rebuilding FAISS index...")
    initialize_rag()
    
    return {"message": f"Successfully processed {file.filename}! You can now ask questions."}
@app.post("/chat")
def chat_endpoint(req: QueryRequest):
    """The endpoint that our React frontend will hit."""
    if not qa_chain:
        raise HTTPException(status_code=500, detail="RAG chain is not ready. Check server logs.")
    
    # Pass the user's question into the LangChain RAG pipeline
    response = qa_chain.invoke({"input": req.question})
    
    return {"answer": response["answer"]}