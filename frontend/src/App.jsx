import { useState, useRef } from 'react'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [generatedImage, setGeneratedImage] = useState(null)
  const [filename, setFilename] = useState('')
  const [isApproving, setIsApproving] = useState(false)
  const [status, setStatus] = useState({ message: '', type: '' }) // type: 'info' | 'success' | 'error'
  
  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setSelectedFile(file)
      setPreviewUrl(URL.createObjectURL(file))
      // Reset generated results when a new file is uploaded
      setGeneratedImage(null)
      setFilename('')
      setStatus({ message: '', type: '' })
    }
  }

  const triggerFileInput = () => {
    fileInputRef.current.click()
  }

  const handleGenerate = async () => {
    if (!selectedFile) return

    setIsGenerating(true)
    setGeneratedImage(null)
    setFilename('')
    setStatus({ message: 'Generating...', type: 'info' })

    const formData = new FormData()
    formData.append('file', selectedFile)

    try {
      const response = await fetch('/generate', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()
      
      if (data.status === 'success' || data.filename) {
        setFilename(data.filename)
        // Use relative path to take advantage of the Vite proxy and avoid any CORS/port conflicts
        const proxiedUrl = `/images/${data.filename}`
        setGeneratedImage(proxiedUrl)
        setStatus({ message: '', type: '' })
      } else {
        throw new Error(data.message || 'Generation failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error generating image: ${err.message}`, type: 'error' })
    } finally {
      setIsGenerating(false)
    }
  }

  const handleApproveAndPost = async () => {
    if (!filename) return

    setIsApproving(true)
    setStatus({ message: 'Posting to Instagram...', type: 'info' })

    try {
      const response = await fetch('/approve', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ filename }),
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setStatus({ message: '✅ Successfully posted to Instagram', type: 'success' })
      } else {
        throw new Error(data.message || 'Approval / Posting failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error posting to Instagram: ${err.message}`, type: 'error' })
    } finally {
      setIsApproving(false)
    }
  }

  return (
    <div className="agent-card">
      <header className="agent-header">
        <h1 className="agent-title">Fashion AI Agent</h1>
        <p className="agent-subtitle">Transform outfit mockups into professional AI models and post straight to Instagram</p>
      </header>

      {/* Upload & Generate Section */}
      <section>
        <div 
          className={`upload-container ${selectedFile ? 'has-file' : ''}`}
          onClick={triggerFileInput}
        >
          <input 
            type="file" 
            ref={fileInputRef}
            className="file-input"
            accept="image/*"
            onChange={handleFileChange}
          />
          
          {previewUrl ? (
            <>
              <img src={previewUrl} alt="Selected Outfit" className="preview-thumbnail" />
              <button 
                className="change-file-btn"
                onClick={(e) => {
                  e.stopPropagation()
                  setSelectedFile(null)
                  setPreviewUrl(null)
                  setGeneratedImage(null)
                  setFilename('')
                  setStatus({ message: '', type: '' })
                }}
              >
                Change Outfit Image
              </button>
            </>
          ) : (
            <>
              <div className="upload-icon">✦</div>
              <div className="upload-text">Choose Outfit Image</div>
              <div className="upload-subtext">Click to browse your computer</div>
            </>
          )}
        </div>

        <div style={{ marginTop: '20px' }}>
          <button 
            className="btn btn-primary"
            onClick={handleGenerate}
            disabled={!selectedFile || isGenerating || isApproving}
          >
            {isGenerating ? (
              <>
                <div className="spinner" />
                Generating...
              </>
            ) : 'Generate'}
          </button>
        </div>
      </section>

      <div className="section-divider" />

      {/* Generated Image Section */}
      <section className="generated-container">
        <h2 className="image-label">Generated Image</h2>
        
        <div className="image-wrapper">
          {generatedImage ? (
            <img 
              src={generatedImage} 
              alt="Generated AI Fashion Model" 
              className="generated-image fade-in"
            />
          ) : (
            <div className="image-placeholder">
              <span className="image-placeholder-icon">✦</span>
              <span>AI fashion model preview will appear here</span>
            </div>
          )}
        </div>
        
        {filename && <div className="image-title-bar">Filename: {filename}</div>}
      </section>

      <div className="section-divider" />

      {/* Approve & Post Section */}
      <section>
        <button 
          className="btn btn-success"
          onClick={handleApproveAndPost}
          disabled={!filename || isGenerating || isApproving}
        >
          {isApproving ? (
            <>
              <div className="spinner" />
              Approving & Posting...
            </>
          ) : 'Approve & Post'}
        </button>
      </section>

      {/* Status Bar */}
      {status.message && (
        <>
          <div className="section-divider" />
          <section>
            <div className={`status-container status-${status.type}`}>
              {status.type === 'info' && <div className="spinner" />}
              {status.type === 'success' && <span className="status-icon">✓</span>}
              {status.type === 'error' && <span className="status-icon">✗</span>}
              <span>{status.message}</span>
            </div>
          </section>
        </>
      )}
    </div>
  )
}

export default App
