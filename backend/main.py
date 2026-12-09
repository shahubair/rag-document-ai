import os
import shutil
import threading
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "sample.pdf"
load_dotenv(BASE_DIR / ".env")

app = FastAPI(title="Document Intelligence RAG API")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vector_store = None
qa_chain = None
initialization_error = None
initialization_lock = threading.Lock()


class QueryRequest(BaseModel):
    question: str


def initialize_rag() -> None:
    global vector_store, qa_chain, initialization_error

    with initialization_lock:
        if qa_chain is not None:
            return

        if not PDF_PATH.exists():
            initialization_error = f"PDF not found: {PDF_PATH.name}"
            return

        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            initialization_error = "GROQ_API_KEY is not configured"
            return

        print("Initializing RAG models...")
        try:
            llm = ChatGroq(
                model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
            )
            embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

            docs = PyPDFLoader(str(PDF_PATH)).load()
            docs = [doc for doc in docs if doc.page_content.strip()]
            if not docs:
                initialization_error = "The PDF contains no extractable text."
                return

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
            )
            splits = text_splitter.split_documents(docs)

            vector_store = FAISS.from_documents(splits, embeddings)
            retriever = vector_store.as_retriever(search_kwargs={"k": 3})

            system_prompt = (
                "You are an intelligent document assistant. Use the retrieved context "
                "to answer the question. If the answer is not in the context, say "
                "'I cannot find the answer in the provided document.'\n\n"
                "Context: {context}"
            )
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", system_prompt),
                    ("human", "{input}"),
                ]
            )
            question_answer_chain = create_stuff_documents_chain(llm, prompt)
            qa_chain = create_retrieval_chain(retriever, question_answer_chain)
            initialization_error = None
            print("RAG pipeline ready.")
        except Exception as exc:
            initialization_error = str(exc)
            print(f"RAG initialization failed: {exc}")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "rag_ready": qa_chain is not None,
        "error": initialization_error,
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    temp_path = PDF_PATH.with_suffix(".upload.pdf")
    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    temp_path.replace(PDF_PATH)

    global qa_chain, vector_store, initialization_error
    qa_chain = None
    vector_store = None
    initialization_error = None
    initialize_rag()

    if qa_chain is None:
        raise HTTPException(
            status_code=500,
            detail=f"PDF uploaded but RAG initialization failed: {initialization_error}",
        )

    return {"message": f"Successfully processed {file.filename}! You can now ask questions."}


@app.post("/chat")
def chat_endpoint(req: QueryRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    initialize_rag()
    if qa_chain is None:
        detail = initialization_error or "RAG chain is not ready."
        raise HTTPException(status_code=500, detail=detail)

    try:
        response = qa_chain.invoke({"input": question})
        return {"answer": response["answer"]}
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AI provider request failed: {exc}",
        ) from exc
