LIVE WORKING URL:https://rag-document-ai.vercel.app/
RAG Document Intelligence
An end-to-end Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and have a real-time conversation with the content using AI.

🚀 Project Overview:
This project consists of a decoupled architecture with a React frontend and a FastAPI backend, bridging the gap between local document processing and cloud-based LLM inference.

🛠️ The Tech Stack
Frontend: React.js, Vite, Axios (deployed on Vercel).

Backend: FastAPI, Python (deployed on Hugging Face Spaces).

AI Orchestration: LangChain.

LLM: Llama 3.1 (via Groq Cloud API).

Vector Database: FAISS (Facebook AI Similarity Search).

Embeddings: HuggingFace (all-MiniLM-L6-v2).

🏗️ Architecture & Workflow
Ingestion: User uploads a PDF through the React interface.

Processing: The backend receives the file, chunks the text using RecursiveCharacterTextSplitter, and generates vector embeddings.

Storage: Embeddings are stored in a local FAISS index for lightning-fast retrieval.

Retrieval: When a question is asked, the system searches the FAISS index for the top 3 most relevant document chunks.

Generation: The retrieved context and the user's question are sent to Llama 3.1 via Groq to generate a grounded, factual response.

💡 Key Challenges & Solutions
1. Monorepo Deployment
Problem: Vercel was failing to build because the React app was inside a /frontend subdirectory.

Solution: Configured the Root Directory setting in Vercel to frontend, allowing the platform to correctly locate package.json and the build scripts.

2. Cross-Origin Communication (CORS)
Problem: The frontend was blocked from talking to the backend due to security policies.

Solution: Implemented CORSMiddleware in FastAPI with allow_origins=["*"] to permit secure communication between the Vercel domain and Hugging Face.

3. Environment Variable Management
Problem: API keys worked locally but failed in the cloud.

Solution: Migrated local .env variables to Hugging Face Secrets to ensure the Groq API key remained secure and accessible during runtime.

4. Efficient API Strategy
Problem: Standard fetch calls were occasionally failing or hard to debug.

Solution: Switched to Axios for better error handling and cleaner request syntax, specifically ensuring the use of direct Hugging Face API URLs.

📖 Lessons Learned
Cache Busting: Learned that browser and CDN caching can often hide successful code updates; mastered "Hard Refreshes" and manual redeployments.

Cloud Protocols: Understood the difference between localhost (127.0.0.1) and public HTTPS endpoints for production-ready apps.

Infrastructure: Gained experience in connecting multiple cloud platforms (GitHub -> Vercel -> Hugging Face -> Groq).
