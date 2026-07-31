import { useState, useRef, useEffect } from 'react'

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

const VideoIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <polygon points="23 7 16 12 23 17 23 7" />
    <rect x="1" y="5" width="15" height="14" rx="2" ry="2" />
  </svg>
)

const CaptionIcon = () => (
  <svg className="icon" viewBox="0 0 24 24">
    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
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

const LogoutIcon = () => (
  <svg className="icon" viewBox="0 0 24 24" style={{ width: '14px', height: '14px' }}>
    <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" />
  </svg>
)

function Login({ onLogin }) {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (password === 'admin@1243') {
      onLogin()
    } else {
      setError('Incorrect password.')
    }
  }

  return (
    <div className="agent-card login-card fade-in">
      <header className="agent-header">
        <h1 className="agent-title">Studio AI</h1>
        <p className="agent-subtitle">Please enter the admin password to access the portal.</p>
      </header>
      
      <form onSubmit={handleSubmit} className="login-form">
        <div className="form-group">
          <label className="form-label" htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            className="form-input"
            placeholder="••••••••"
            value={password}
            onChange={(e) => {
              setPassword(e.target.value)
              if (error) setError('')
            }}
            required
            autoFocus
          />
        </div>
        
        {error && (
          <div className="login-error fade-in">
            <span className="error-icon">✗</span>
            <span>{error}</span>
          </div>
        )}
        
        <button type="submit" className="btn btn-primary" style={{ marginTop: '16px' }}>
          Login
        </button>
      </form>
    </div>
  )
}

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(() => localStorage.getItem("isAuthenticated") === "true")
  const [currentPath, setCurrentPath] = useState(window.location.pathname)

  useEffect(() => {
    const handlePopState = () => {
      setCurrentPath(window.location.pathname)
    }
    window.addEventListener('popstate', handlePopState)
    return () => window.removeEventListener('popstate', handlePopState)
  }, [])

  useEffect(() => {
    if (!isAuthenticated && currentPath !== '/login') {
      window.history.replaceState({}, '', '/login')
      setCurrentPath('/login')
    } else if (isAuthenticated && currentPath === '/login') {
      window.history.replaceState({}, '', '/')
      setCurrentPath('/')
    }
  }, [isAuthenticated, currentPath])

  const navigate = (path) => {
    window.history.pushState({}, '', path)
    setCurrentPath(path)
  }

  const handleLogin = () => {
    localStorage.setItem("isAuthenticated", "true")
    setIsAuthenticated(true)
    navigate('/')
  }

  const handleLogout = () => {
    localStorage.removeItem("isAuthenticated")
    setIsAuthenticated(false)
    navigate('/login')
  }

  const [uploadedFiles, setUploadedFiles] = useState([])
  const [isGenerating, setIsGenerating] = useState(false)
  const [isGeneratingVideo, setIsGeneratingVideo] = useState(false)
  const [isGeneratingCaption, setIsGeneratingCaption] = useState(false)
  const [generatedImages, setGeneratedImages] = useState([])
  const [generatedVideo, setGeneratedVideo] = useState(null)
  const [caption, setCaption] = useState('')
  const [hashtags, setHashtags] = useState('')
  const [fullscreenImage, setFullscreenImage] = useState(null)
  const [isPostingCarousel, setIsPostingCarousel] = useState(false)
  const [isPostingReel, setIsPostingReel] = useState(false)
  const [isCleaningCloudinary, setIsCleaningCloudinary] = useState(false)
  const [dragActive, setDragActive] = useState(false)
  const [status, setStatus] = useState({ message: '', type: '' })
  
  const fileInputRef = useRef(null)

  // Derived: any blocking operation is in progress
  const isBusy = isGenerating || isGeneratingVideo || isGeneratingCaption || isPostingCarousel || isPostingReel || isCleaningCloudinary

  // Build combined caption string for Instagram (caption + newlines + hashtags)
  const getFullCaption = () => {
    const parts = []
    if (caption.trim()) parts.push(caption.trim())
    if (hashtags.trim()) parts.push(hashtags.trim())
    return parts.join('\n\n')
  }

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files)
    if (files.length > 0) {
      processFiles(files)
    }
    e.target.value = null
  }

  const processFiles = (newFiles) => {
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    const invalidFiles = newFiles.filter(f => !allowedTypes.includes(f.type))
    if (invalidFiles.length > 0) {
      setStatus({ message: 'Unsupported file type. Please upload JPG, PNG or WEBP.', type: 'error' })
      return
    }

    if (uploadedFiles.length + newFiles.length > 6) {
      setStatus({ message: 'A maximum of 6 outfit images can be uploaded.', type: 'error' })
      return
    }

    const fileObjects = newFiles.map(file => ({
      file,
      previewUrl: URL.createObjectURL(file)
    }))

    setUploadedFiles(prev => [...prev, ...fileObjects])

    // Reset generated results when new files are added
    setGeneratedImages([])
    setGeneratedVideo(null)
    setCaption('')
    setHashtags('')
    setStatus({ message: '', type: '' })
  }

  const removeFile = (indexToRemove) => {
    setUploadedFiles(prev => {
      const updated = prev.filter((item, i) => {
        if (i === indexToRemove) {
          URL.revokeObjectURL(item.previewUrl)
          return false
        }
        return true
      })
      return updated
    })
    // Reset generated results when files are removed
    setGeneratedImages([])
    setGeneratedVideo(null)
    setCaption('')
    setHashtags('')
    setStatus({ message: '', type: '' })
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
 
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      processFiles(Array.from(e.dataTransfer.files))
    }
  }

  const triggerFileInput = () => {
    if (!isBusy) {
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
    
    const clean = filename.split('.')[0].replace(/_/g, ' ')
    return clean.charAt(0).toUpperCase() + clean.slice(1)
  }

  // ── Generate Images (carousel only) ──
  const handleGenerateImages = async () => {
    if (uploadedFiles.length === 0) return

    setIsGenerating(true)
    setGeneratedImages([])
    setStatus({ message: 'Generating AI fashion model images...', type: 'info' })

    const formData = new FormData()
    uploadedFiles.forEach(item => {
      formData.append('files', item.file)
    })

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
        setStatus({ message: '✨ Fashion images generated successfully!', type: 'success' })
      } else {
        throw new Error(data.message || 'Image generation failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error generating images: ${err.message}`, type: 'error' })
    } finally {
      setIsGenerating(false)
    }
  }

  // ── Generate Video Reel ──
  const handleGenerateVideo = async () => {
    if (uploadedFiles.length === 0) return

    setIsGeneratingVideo(true)
    setGeneratedVideo(null)
    setStatus({ message: 'Generating fashion reel video (~8s)...', type: 'info' })

    const formData = new FormData()
    uploadedFiles.forEach(item => {
      formData.append('files', item.file)
    })

    try {
      const response = await fetch('/generate-video', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success' && data.video) {
        setGeneratedVideo({
          filename: data.video.filename,
          proxied_url: `/videos/${data.video.filename}`,
        })
        setStatus({ message: '🎬 Fashion reel generated successfully!', type: 'success' })
      } else {
        throw new Error(data.message || 'Video generation failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error generating video: ${err.message}`, type: 'error' })
    } finally {
      setIsGeneratingVideo(false)
    }
  }

  // ── Generate Caption & Hashtags ──
  const handleGenerateCaption = async () => {
    if (uploadedFiles.length === 0) return

    setIsGeneratingCaption(true)
    setStatus({ message: 'Generating caption & hashtags...', type: 'info' })

    const formData = new FormData()
    uploadedFiles.forEach(item => {
      formData.append('files', item.file)
    })

    try {
      const response = await fetch('/generate-caption', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setCaption(data.caption || '')
        setHashtags(data.hashtags || '')
        setStatus({ message: '📝 Caption & hashtags generated!', type: 'success' })
      } else {
        throw new Error(data.message || 'Caption generation failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error generating caption: ${err.message}`, type: 'error' })
    } finally {
      setIsGeneratingCaption(false)
    }
  }

  // ── Post Carousel to Instagram ──
  const handlePostCarousel = async () => {
    if (generatedImages.length === 0) return

    setIsPostingCarousel(true)
    setStatus({ message: 'Posting carousel to Instagram...', type: 'info' })

    const filenames = generatedImages.map(img => img.filename)

    try {
      const response = await fetch('/approve-carousel', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          filenames,
          caption: getFullCaption(),
        }),
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setStatus({ message: '✅ Carousel posted to Instagram!', type: 'success' })
      } else {
        throw new Error(data.message || 'Carousel posting failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error posting carousel: ${err.message}`, type: 'error' })
    } finally {
      setIsPostingCarousel(false)
    }
  }

  // ── Post Reel to Instagram ──
  const handlePostReel = async () => {
    if (!generatedVideo) return

    setIsPostingReel(true)
    setStatus({ message: 'Posting reel to Instagram...', type: 'info' })

    try {
      const response = await fetch('/approve-reel', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          video_filename: generatedVideo.filename,
          caption: getFullCaption(),
        }),
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setStatus({ message: '✅ Reel posted to Instagram!', type: 'success' })
      } else {
        throw new Error(data.message || 'Reel posting failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error posting reel: ${err.message}`, type: 'error' })
    } finally {
      setIsPostingReel(false)
    }
  }

  // ── Clean Cloudinary ──
  const handleCleanCloudinary = async () => {
    setIsCleaningCloudinary(true)
    setStatus({ message: 'Cleaning Cloudinary assets older than 15 days...', type: 'info' })

    try {
      const response = await fetch('/cloudinary/cleanup', {
        method: 'POST',
      })

      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`)
      }

      const data = await response.json()

      if (data.status === 'success') {
        setStatus({
          message: `✨ Cloudinary cleaned successfully! Deleted ${data.deleted_images} images and ${data.deleted_videos} videos.`,
          type: 'success',
        })
      } else {
        throw new Error(data.message || 'Cloudinary cleanup failed.')
      }
    } catch (err) {
      console.error(err)
      setStatus({ message: `Error cleaning Cloudinary: ${err.message}`, type: 'error' })
    } finally {
      setIsCleaningCloudinary(false)
    }
  }

  const downloadFile = async (url, name) => {
    if (!url || !name) return

    try {
      setStatus({ message: 'Downloading...', type: 'info' })
      const response = await fetch(url)
      if (!response.ok) {
        throw new Error(`Failed to fetch: ${response.statusText}`)
      }
      const blob = await response.blob()
      const blobUrl = URL.createObjectURL(blob)

      const link = document.createElement('a')
      link.href = blobUrl
      link.download = name
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(blobUrl)

      setStatus({ message: '✅ Downloaded successfully', type: 'success' })
    } catch (err) {
      console.error(err)
      setStatus({ message: `Download failed: ${err.message}`, type: 'error' })
    }
  }

  const dismissStatus = () => {
    setStatus({ message: '', type: '' })
  }

  // Whether caption section should be visible
  const showCaptionSection = caption || hashtags || isGeneratingCaption || generatedImages.length > 0 || generatedVideo

  if (!isAuthenticated) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className="agent-card">
      <button className="logout-btn" onClick={handleLogout} title="Logout">
        <LogoutIcon /> Logout
      </button>

      <header className="agent-header">
        <h1 className="agent-title">Studio AI</h1>
        <p className="agent-subtitle">Transform outfit mockups into high-fidelity AI-model catalog shoots and share directly to social media.</p>
      </header>

      <div className="agent-grid">
        {/* Left Panel: Upload & Control */}
        <div className="agent-panel">
          <h2 className="panel-title">
            <span>1. Outfit Reference</span>
            {uploadedFiles.length > 0 && <span className="badge">Selected ({uploadedFiles.length})</span>}
          </h2>
          
          <div 
            className={`upload-container ${uploadedFiles.length > 0 ? 'has-file' : ''} ${dragActive ? 'drag-active' : ''}`}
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
              disabled={isBusy}
              multiple
            />
            
            {uploadedFiles.length > 0 ? (
              <div style={{ width: '100%' }} onClick={(e) => e.stopPropagation()}>
                <div className="upload-subtext" style={{ textAlign: 'center', marginBottom: '12px' }}>
                  Upload 1–6 images of the same outfit for the best results.
                </div>
                <div className="thumbnails-grid">
                  {uploadedFiles.map((item, index) => (
                    <div className="thumbnail-wrapper" key={index}>
                      <img src={item.previewUrl} alt={`Outfit ${index + 1}`} className="thumbnail-image" />
                      <button 
                        type="button"
                        className="thumbnail-remove-btn"
                        onClick={() => removeFile(index)}
                        title="Remove image"
                        disabled={isBusy}
                      >
                        <CloseIcon />
                      </button>
                    </div>
                  ))}
                  {uploadedFiles.length < 6 && (
                    <div 
                      className="add-thumbnail-btn" 
                      onClick={() => triggerFileInput()}
                    >
                      +
                      <span style={{ fontSize: '10px', marginTop: '4px' }}>Add</span>
                    </div>
                  )}
                </div>
                <button 
                  className="change-file-btn"
                  style={{ display: 'block', margin: '0 auto' }}
                  disabled={isBusy}
                  onClick={() => {
                    uploadedFiles.forEach(item => URL.revokeObjectURL(item.previewUrl))
                    setUploadedFiles([])
                    setGeneratedImages([])
                    setGeneratedVideo(null)
                    setCaption('')
                    setHashtags('')
                    setStatus({ message: '', type: '' })
                  }}
                >
                  <TrashIcon /> Clear All
                </button>
              </div>
            ) : (
              <>
                <div className="upload-icon">✦</div>
                <div className="upload-text">Upload Outfit Images</div>
                <div className="upload-subtext" style={{ marginBottom: '8px' }}>
                  Upload 1–6 images of the same outfit for the best results.
                </div>
                <div className="upload-examples-list">
                  <span className="upload-example-badge">Front View</span>
                  <span className="upload-example-badge">Back View</span>
                  <span className="upload-example-badge">Side View</span>
                  <span className="upload-example-badge">Close-up Details</span>
                  <span className="upload-example-badge">Fabric Texture</span>
                </div>
              </>
            )}
          </div>

          {/* Generate Buttons Row */}
          <div className="generate-buttons-group" style={{ marginTop: '24px', display: 'flex', gap: '12px' }}>
            <button 
              className="btn btn-primary"
              style={{ flex: 1 }}
              onClick={handleGenerateImages}
              disabled={uploadedFiles.length === 0 || isBusy}
            >
              {isGenerating ? (
                <>
                  <div className="spinner" />
                  Generating...
                </>
              ) : (
                <>
                  <SparklesIcon /> Generate Images
                </>
              )}
            </button>

            <button
              className="btn btn-video"
              style={{ flex: 1 }}
              onClick={handleGenerateVideo}
              disabled={uploadedFiles.length === 0 || isBusy}
            >
              {isGeneratingVideo ? (
                <>
                  <div className="spinner" />
                  Generating...
                </>
              ) : (
                <>
                  <VideoIcon /> Generate Reel
                </>
              )}
            </button>
          </div>

          {/* Generate Caption Button */}
          <div style={{ marginTop: '12px' }}>
            <button
              className="btn btn-caption"
              onClick={handleGenerateCaption}
              disabled={uploadedFiles.length === 0 || isBusy}
            >
              {isGeneratingCaption ? (
                <>
                  <div className="spinner" />
                  Generating Caption...
                </>
              ) : (
                <>
                  <CaptionIcon /> Generate Caption & Hashtags
                </>
              )}
            </button>
          </div>

          {/* Clean Cloudinary Button */}
          <div style={{ marginTop: '12px' }}>
            <button
              className="btn btn-cleanup"
              onClick={handleCleanCloudinary}
              disabled={isBusy}
            >
              {isCleaningCloudinary ? (
                <>
                  <div className="spinner" />
                  Cleaning...
                </>
              ) : (
                <>
                  <TrashIcon /> Clean Cloudinary
                </>
              )}
            </button>
          </div>

          {/* Caption & Hashtags Editor */}
          {showCaptionSection && (
            <div className="caption-section fade-in" style={{ marginTop: '20px' }}>
              <h2 className="panel-title" style={{ marginBottom: '12px' }}>
                <span>📝 Caption & Hashtags</span>
                {(caption || hashtags) && <span className="badge">Editable</span>}
              </h2>

              <div className="caption-field">
                <label className="caption-label">Caption</label>
                <textarea
                  className="caption-textarea"
                  placeholder={isGeneratingCaption ? 'Generating...' : 'Click "Generate Caption & Hashtags" or type your own...'}
                  value={caption}
                  onChange={(e) => setCaption(e.target.value)}
                  rows={3}
                  disabled={isGeneratingCaption}
                />
              </div>

              <div className="caption-field" style={{ marginTop: '12px' }}>
                <label className="caption-label">Hashtags</label>
                <textarea
                  className="caption-textarea caption-hashtags"
                  placeholder={isGeneratingCaption ? 'Generating...' : '#fashion #style ...'}
                  value={hashtags}
                  onChange={(e) => setHashtags(e.target.value)}
                  rows={2}
                  disabled={isGeneratingCaption}
                />
              </div>

              {(caption || hashtags) && (
                <div className="caption-preview" style={{ marginTop: '12px' }}>
                  <label className="caption-label">Preview</label>
                  <div className="caption-preview-text">
                    {getFullCaption() || <span style={{ color: 'var(--text-muted)' }}>Empty — add a caption or hashtags above</span>}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Right Panel: Output & Actions */}
        <div className="agent-panel">
          <h2 className="panel-title">
            <span>2. Generated Output</span>
            {(generatedImages.length > 0 || generatedVideo) && <span className="badge">Ready</span>}
          </h2>
          
          {(isGenerating || isGeneratingVideo) && generatedImages.length === 0 && !generatedVideo ? (
            <div className="generated-container">
              <div className="image-wrapper">
                {uploadedFiles.length > 0 && (
                  <img 
                    src={uploadedFiles[0].previewUrl} 
                    alt="Analyzing..." 
                    className="generated-image" 
                    style={{ opacity: 0.3, filter: 'grayscale(50%) blur(1px)' }}
                  />
                )}
                <div className="scanner-overlay" />
                <div className="scanner-line" />
                <div className="image-placeholder" style={{ position: 'absolute', zIndex: 10 }}>
                  <div className="spinner spinner-large" />
                  <span style={{ color: '#c084fc', fontWeight: 600 }}>
                    {isGenerating ? 'Synthesizing Fashion...' : 'Creating Reel...'}
                  </span>
                </div>
              </div>
            </div>
          ) : (generatedImages.length > 0 || generatedVideo) ? (
            <div className="generated-results-container">

              {/* ── Image Grid + Post Carousel ── */}
              {generatedImages.length > 0 && (
                <>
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
                            onClick={() => downloadFile(img.proxied_url, img.filename)}
                            title="Download Shoot"
                            disabled={isBusy}
                          >
                            <DownloadIcon /> Download
                          </button>
                          <button 
                            className="btn-card-action"
                            onClick={() => setFullscreenImage(img.proxied_url)}
                            title="Open Fullscreen"
                            disabled={isBusy}
                          >
                            <FullscreenIcon /> Fullscreen
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="action-buttons-group" style={{ marginTop: '16px' }}>
                    <button 
                      className="btn btn-success"
                      onClick={handlePostCarousel}
                      disabled={isBusy}
                    >
                      {isPostingCarousel ? (
                        <>
                          <div className="spinner" />
                          Posting Carousel...
                        </>
                      ) : (
                        <>
                          <InstagramIcon /> Post Carousel to Instagram
                        </>
                      )}
                    </button>
                  </div>
                </>
              )}

              {/* ── Video Reel Preview + Post Reel ── */}
              {generatedVideo && (
                <>
                  <div className="generated-card fade-in" style={{ marginTop: generatedImages.length > 0 ? '24px' : '0' }}>
                    <div className="generated-card-header">
                      <div className="generated-card-title">🎬 Fashion Reel</div>
                    </div>
                    <div className="generated-card-image-wrapper" style={{ background: '#0a0a0a' }}>
                      <video
                        controls
                        src={generatedVideo.proxied_url}
                        style={{
                          width: '100%',
                          maxHeight: '400px',
                          borderRadius: '8px',
                          objectFit: 'contain',
                        }}
                      />
                    </div>
                    <div className="generated-card-actions">
                      <button
                        className="btn-card-action"
                        onClick={() => downloadFile(generatedVideo.proxied_url, generatedVideo.filename)}
                        title="Download Reel"
                        disabled={isBusy}
                      >
                        <DownloadIcon /> Download
                      </button>
                    </div>
                  </div>

                  <div className="action-buttons-group" style={{ marginTop: '16px' }}>
                    <button
                      className="btn btn-reel"
                      onClick={handlePostReel}
                      disabled={isBusy}
                    >
                      {isPostingReel ? (
                        <>
                          <div className="spinner" />
                          Posting Reel...
                        </>
                      ) : (
                        <>
                          <InstagramIcon /> Post Reel to Instagram
                        </>
                      )}
                    </button>
                  </div>
                </>
              )}

              {/* Spinner if still generating the other type */}
              {isGenerating && (
                <div className="inline-loading" style={{ marginTop: '16px', textAlign: 'center', color: '#c084fc' }}>
                  <div className="spinner" style={{ display: 'inline-block', marginRight: '8px' }} />
                  Generating images...
                </div>
              )}
              {isGeneratingVideo && (
                <div className="inline-loading" style={{ marginTop: '16px', textAlign: 'center', color: '#38bdf8' }}>
                  <div className="spinner" style={{ display: 'inline-block', marginRight: '8px' }} />
                  Generating reel...
                </div>
              )}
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
