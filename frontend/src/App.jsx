import { useState, useRef } from 'react'

// Inline SVG Icons for premium appearance without adding heavy dependencies
const UploadIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12" />
  </svg>
)

const CheckIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <polyline points="20 6 9 17 4 12" />
  </svg>
)

const TrashIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <polyline points="3 6 5 6 21 6" />
    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
  </svg>
)

const DownloadIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3" />
  </svg>
)

const InstagramIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <rect x="2" y="2" width="20" height="20" rx="5" ry="5" />
    <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z" />
    <line x1="17.5" y1="6.5" x2="17.51" y2="6.5" />
  </svg>
)

const SparklesIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83" />
  </svg>
)

const CloseIcon = () => (
  <svg className="icon" viewBox="0 0 24 24" style={{ width: '14px', height: '14px' }}>
    <line x1="18" y1="6" x2="6" y2="18" />
    <line x1="6" y1="6" x2="18" y2="18" />
  </svg>
)

const FullscreenIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" />
  </svg>
)

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [generatedImages, setGeneratedImages] = useState([])
  const [fullscreenImage, setFullscreenImage] = useState(null)
  const [isApproving, setIsApproving] = useState(false)
  const [dragActive, setDragActive] = useState(false)
  const [status, setStatus] = useState({ message: '', type: '' }) // type: 'info' | 'success' | 'error'
  
  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      processFile(file)
    }
  }

  const processFile = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file)
      setPreviewUrl(URL.createObjectURL(file))
      // Reset generated results when a new file is uploaded
      setGeneratedImages([])
      setStatus({ message: '', type: '' })
    } else {
      setStatus({ message: 'Unsupported file type. Please upload an image.', type: 'error' })
    }
  }

  // Drag and Drop Handlers
  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
 
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFile(e.dataTransfer.files[0])
    }
  }

  const triggerFileInput = () => {
    if (!isGenerating && !isApproving) {
      fileInputRef.current.click()
    }
  }

  const getTitleFromFilename = (filename) => {
    if (!filename) return ''
    const lower = filename.toLowerCase()
    if (lower.includes('fashion_catalogue')) return 'Catalogue'
    if (lower.includes('editorial_showcase')) return 'Editorial Showcase'
    if (lower.includes('close_up')) return 'Close-up'
    if (lower.includes('mannequin')) return 'Mannequin'
    
    // Fallback formatting
    const clean = filename.split('.')[0].replace(/_/g, ' ')
    return clean.charAt(0).toUpperCase() + clean.slice(1)
  }

  const handleGenerate = async () => {
    if (!selectedFile) return

    setIsGenerating(true)
    setGeneratedImages([])
    setStatus({ message: 'Generating professional AI fashion model...', type: 'info' })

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
      
      if (data.status === 'success' && data.images) {
        const proxiedImages = data.images.map(img => ({
          filename: img.filename,
          proxied_url: `/images/${img.filename}`
        }))
        setGeneratedImages(proxiedImages)
        setStatus({ message: '✨ Fashion models generated successfully!', type: 'success' })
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
    if (generatedImages.length === 0) return

    setIsApproving(true)
    setStatus({ message: 'Uploading to Cloudinary & publishing to Instagram...', type: 'info' })

    const filenames = generatedImages.map(img => img.filename)

    try {
      const response = await fetch('/approve-carousel', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ filenames }),
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setStatus({ message: '✅ Successfully posted carousel to Instagram!', type: 'success' })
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

  const downloadGeneratedImage = async (imageUrl, imageName) => {
    if (!imageUrl || !imageName) return

    try {
      setStatus({ message: 'Downloading image...', type: 'info' })
      const response = await fetch(imageUrl)
      if (!response.ok) {
        throw new Error(`Failed to fetch image: ${response.statusText}`)
      }
      const blob = await response.blob()
      const blobUrl = URL.createObjectURL(blob)

      const link = document.createElement('a')
      link.href = blobUrl
      link.download = imageName || 'fashion-ai-model.png'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(blobUrl)

      setStatus({ message: '✅ Image downloaded successfully', type: 'success' })
    } catch (err) {
      console.error(err)
      setStatus({ message: `Download failed: ${err.message}`, type: 'error' })
    }
  }

  const dismissStatus = () => {
    setStatus({ message: '', type: '' })
  }

  return (
    <div className="agent-card">
      <header className="agent-header">
        <h1 className="agent-title">Fashion AI Agent</h1>
        <p className="agent-subtitle">Transform outfit mockups into high-fidelity AI-model catalog shoots and share directly to social media.</p>
      </header>

      <div className="agent-grid">
        {/* Left Panel: Upload & Control */}
        <div className="agent-panel">
          <h2 className="panel-title">
            <span>1. Outfit Reference</span>
            {selectedFile && <span className="badge">Selected</span>}
          </h2>
          
          <div 
            className={`upload-container ${selectedFile ? 'has-file' : ''} ${dragActive ? 'drag-active' : ''}`}
            onClick={triggerFileInput}
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
          >
            <input 
              type="file" 
              ref={fileInputRef}
              className="file-input"
              accept="image/*"
              onChange={handleFileChange}
              disabled={isGenerating || isApproving}
            />
            
            {previewUrl ? (
              <>
                <img src={previewUrl} alt="Selected Outfit" className="preview-thumbnail" />
                <button 
                  className="change-file-btn"
                  disabled={isGenerating || isApproving}
                  onClick={(e) => {
                    e.stopPropagation()
                    setSelectedFile(null)
                    setPreviewUrl(null)
                    setGeneratedImages([])
                    setStatus({ message: '', type: '' })
                  }}
                >
                  <TrashIcon /> Remove Outfit
                </button>
              </>
            ) : (
              <>
                <div className="upload-icon">✦</div>
                <div className="upload-text">Choose or Drag Outfit Image</div>
                <div className="upload-subtext">Supports PNG, JPG, WEBP</div>
              </>
            )}
          </div>

          <div style={{ marginTop: '24px' }}>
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
              ) : (
                <>
                  <SparklesIcon /> Generate AI Model
                </>
              )}
            </button>
          </div>
        </div>

        {/* Right Panel: Output & Actions */}
        <div className="agent-panel">
          <h2 className="panel-title">
            <span>2. Generated Output</span>
            {generatedImages.length > 0 && <span className="badge">Ready</span>}
          </h2>
          
          {isGenerating ? (
            <div className="generated-container">
              <div className="image-wrapper">
                {/* Dynamic scan line effect over original outfit while generating */}
                {previewUrl && (
                  <img 
                    src={previewUrl} 
                    alt="Analyzing..." 
                    className="generated-image" 
                    style={{ opacity: 0.3, filter: 'grayscale(50%) blur(1px)' }}
                  />
                )}
                <div className="scanner-overlay" />
                <div className="scanner-line" />
                <div className="image-placeholder" style={{ position: 'absolute', zIndex: 10 }}>
                  <div className="spinner spinner-large" />
                  <span style={{ color: '#c084fc', fontWeight: 600 }}>Synthesizing Fashion...</span>
                </div>
              </div>
            </div>
          ) : generatedImages.length > 0 ? (
            <div className="generated-results-container">
              <div className="generated-grid">
                {generatedImages.map((img, index) => (
                  <div className="generated-card fade-in" key={img.filename || index}>
                    <div className="generated-card-header">
                      <div className="generated-card-title">{getTitleFromFilename(img.filename)}</div>
                    </div>
                    <div className="generated-card-image-wrapper">
                      <img 
                        src={img.proxied_url} 
                        alt={getTitleFromFilename(img.filename)} 
                        className="generated-card-image"
                      />
                    </div>
                    <div className="generated-card-actions">
                      <button 
                        className="btn-card-action"
                        onClick={() => downloadGeneratedImage(img.proxied_url, img.filename)}
                        title="Download Shoot"
                        disabled={isApproving}
                      >
                        <DownloadIcon /> Download
                      </button>
                      <button 
                        className="btn-card-action"
                        onClick={() => setFullscreenImage(img.proxied_url)}
                        title="Open Fullscreen"
                        disabled={isApproving}
                      >
                        <FullscreenIcon /> Fullscreen
                      </button>
                    </div>
                  </div>
                ))}
              </div>
              
              <div className="action-buttons-group">
                <button 
                  className="btn btn-success"
                  onClick={handleApproveAndPost}
                  disabled={isGenerating || isApproving}
                >
                  {isApproving ? (
                    <>
                      <div className="spinner" />
                      Posting Carousel to Instagram...
                    </>
                  ) : (
                    <>
                      <InstagramIcon /> Approve & Post Carousel
                    </>
                  )}
                </button>
              </div>
            </div>
          ) : (
            <div className="generated-container">
              <div className="image-wrapper">
                <div className="image-placeholder">
                  <span className="image-placeholder-icon">✦</span>
                  <span>AI model shoot preview will appear here</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Elegant Status Toast */}
      {status.message && (
        <div className={`status-container status-${status.type}`}>
          {status.type === 'info' && <div className="spinner" />}
          {status.type === 'success' && <CheckIcon />}
          {status.type === 'error' && <span className="status-icon">✗</span>}
          <span>{status.message}</span>
          <button 
            className="status-dismiss-btn" 
            onClick={dismissStatus} 
            title="Dismiss Status"
          >
            <CloseIcon />
          </button>
        </div>
      )}

      {/* Fullscreen Modal Overlay */}
      {fullscreenImage && (
        <div className="fullscreen-overlay" onClick={() => setFullscreenImage(null)}>
          <button className="fullscreen-close-btn" onClick={() => setFullscreenImage(null)}>
            <CloseIcon />
          </button>
          <div className="fullscreen-content" onClick={(e) => e.stopPropagation()}>
            <img src={fullscreenImage} alt="Fullscreen View" className="fullscreen-image" />
          </div>
        </div>
      )}
    </div>
  )
}

export default App
