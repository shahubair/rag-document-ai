import { useState } from 'react'
import axios from 'axios'

const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')

  // Updated: File Upload using Axios
  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    
    setUploadStatus('⏳ Uploading and processing document...');
    setAnswer(''); 
    
    try {
      // Axios handles the method and response check automatically
      await axios.post(`${API_URL}/upload`, formData);
      setUploadStatus('✅ Document ready! Ask a question below.');
    } catch (error) {
      console.error(error);
      setUploadStatus(
        `⚠️ Error: ${error.response?.data?.detail || 'Backend might be sleeping or unreachable.'}`
      )
    }
  }

  // Updated: Chat function using Axios
  const askQuestion = async () => {
    if (!question) return;
    setLoading(true);
    setAnswer('');
    
    try {
      const res = await axios.post(`${API_URL}/chat`, { 
        question 
      });
      // Axios puts the result in 'data', no need for .json()
      setAnswer(res.data.answer);
    } catch (error) {
      console.error(error);
      setAnswer(
        `⚠️ ${error.response?.data?.detail || 'Error connecting to the AI backend.'}`
      )
    }
    
    setLoading(false);
  }

  return (
    <div style={{ padding: '40px', fontFamily: 'system-ui, sans-serif', maxWidth: '700px', margin: '0 auto' }}>
      <h1 style={{ color: '#333' }}>📄 RAG Document Intelligence version 2</h1>
      <p style={{ color: '#666' }}>Upload a PDF, then ask the AI questions about it.</p>
      
      <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#e9ecef', borderRadius: '8px' }}>
        <input 
          type="file" 
          accept=".pdf" 
          onChange={handleFileUpload} 
          style={{ marginBottom: '10px' }}
        />
        {uploadStatus && (
          <div style={{ 
            fontSize: '14px', 
            fontWeight: 'bold', 
            color: uploadStatus.includes('✅') ? 'green' : '#d9534f' 
          }}>
            {uploadStatus}
          </div>
        )}
      </div>

      <textarea 
        value={question} 
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="e.g., What are the main skills listed in this document?"
        style={{ 
          width: '100%', 
          height: '100px', 
          marginBottom: '15px', 
          padding: '15px',
          borderRadius: '8px',
          border: '1px solid #ccc',
          fontSize: '16px',
          boxSizing: 'border-box'
        }}
      />
      <br/>
      <button 
        onClick={askQuestion} 
        disabled={loading} 
        style={{ 
          padding: '12px 24px', 
          backgroundColor: loading ? '#999' : '#007BFF', 
          color: 'white',
          border: 'none',
          borderRadius: '6px',
          cursor: loading ? 'not-allowed' : 'pointer',
          fontSize: '16px',
          fontWeight: 'bold',
          width: '100%'
        }}
      >
        {loading ? 'Analyzing Document...' : 'Ask AI'}
      </button>
      
      {answer && (
        <div style={{ 
          marginTop: '30px', 
          padding: '25px', 
          backgroundColor: '#f8f9fa', 
          borderRadius: '8px',
          borderLeft: '5px solid #007BFF',
          lineHeight: '1.6'
        }}>
          <strong style={{ color: '#007BFF' }}>AI Response:</strong>
          <p style={{ marginTop: '10px', color: '#333', whiteSpace: 'pre-wrap' }}>{answer}</p>
        </div>
      )}
    </div>
  )
}

export default App;