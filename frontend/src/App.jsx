import { useState } from 'react'

function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')

  // NEW: Function to handle file uploads
  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    
    setUploadStatus('⏳ Uploading and processing document...');
    setAnswer(''); // Clear old answers
    
    try {
      const res = await fetch('https://shahubair-rag-document-ai.hf.space/upload', {
        method: 'POST',
        body: formData // Note: Do not set Content-Type header manually when using FormData
      });
      
      if (res.ok) {
        setUploadStatus('✅ Document ready! Ask a question below.');
      } else {
        setUploadStatus('⚠️ Failed to process document.');
      }
    } catch (error) {
      setUploadStatus("⚠️ Error connecting to the backend.");
    }
  }

  // OLD: Chat function (remains the same)
  const askQuestion = async () => {
    if (!question) return;
    setLoading(true);
    setAnswer('');
    
    try {
      const res = await fetch('https://shahubair-rag-document-ai.hf.space/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      });
      
      const data = await res.json();
      setAnswer(data.answer);
    } catch (error) {
      setAnswer("⚠️ Error connecting to the Python backend.");
    }
    
    setLoading(false);
  }

  return (
    <div style={{ padding: '40px', fontFamily: 'system-ui, sans-serif', maxWidth: '700px', margin: '0 auto' }}>
      <h1 style={{ color: '#333' }}>📄 RAG Document Intelligence</h1>
      <p style={{ color: '#666' }}>Upload a PDF, then ask the AI questions about it.</p>
      
      {/* NEW: File Upload UI */}
      <div style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#e9ecef', borderRadius: '8px' }}>
        <input 
          type="file" 
          accept=".pdf" 
          onChange={handleFileUpload} 
          style={{ marginBottom: '10px' }}
        />
        {uploadStatus && <div style={{ fontSize: '14px', fontWeight: 'bold', color: uploadStatus.includes('✅') ? 'green' : '#d9534f' }}>{uploadStatus}</div>}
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
          fontSize: '16px'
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
          fontWeight: 'bold'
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
          <p style={{ marginTop: '10px', color: '#333' }}>{answer}</p>
        </div>
      )}
    </div>
  )
}

export default App