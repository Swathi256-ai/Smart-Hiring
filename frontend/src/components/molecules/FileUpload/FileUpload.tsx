import { useRef, useState } from 'react'
import { Button } from '../../atoms/Button/Button'
import { LoadingSpinner } from '../../atoms/LoadingSpinner/LoadingSpinner'
import { processFiles } from '../../../services/api'
import './FileUpload.css'

interface FileUploadProps {
  onError: (error: string) => void
}

export const FileUpload = ({ onError }: FileUploadProps) => {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [isProcessing, setIsProcessing] = useState(false)

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const files = Array.from(e.target.files)
      // Filter for PDF and Word files only
      const supportedFiles = files.filter(file => {
        const extension = file.name.split('.').pop()?.toLowerCase()
        return ['pdf', 'docx'].includes(extension || '')
      })
      setSelectedFiles(supportedFiles)
    }
  }

  const handleClear = () => {
    setSelectedFiles([])
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleDownloadFiles = async () => {
    if (selectedFiles.length === 0) {
      onError('Please select at least one file')
      return
    }

    setIsProcessing(true)
    try {
      // Call the API to process files
      const { blob, filename } = await processFiles(selectedFiles)
      
      // Use filename from response header if available, otherwise use default
      const downloadFilename = filename || 'processed_files.zip'
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = downloadFilename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      const errorMessage = error instanceof Error 
        ? error.message 
        : 'Failed to process files. Please try again.'
      onError(errorMessage)
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <section className="file-upload">
      <section className="upload-area">
        <input
          ref={fileInputRef}
          type="file"
          id="file-input"
          multiple
          accept=".pdf,.docx"
          onChange={handleFileSelect}
          className="file-input"
        />
        <label htmlFor="file-input" className="file-label">
          <svg
            width="48"
            height="48"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
          >
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
            <polyline points="17 8 12 3 7 8" />
            <line x1="12" y1="3" x2="12" y2="15" />
          </svg>
          <span>Click to select files or drag and drop</span>
          <span className="file-types">PDF, DOCX</span>
        </label>
      </section>

      {selectedFiles.length > 0 && (
        <section className="file-list">
          <h3>Selected Files ({selectedFiles.length})</h3>
          <ul>
            {selectedFiles.map((file, index) => {
              const extension = file.name.split('.').pop()?.toLowerCase()
              const isPdfOrWord = ['pdf', 'docx'].includes(extension || '')
              return (
                <li key={index}>
                  <span className="file-name">{file.name}</span>
                  <span className="file-size">
                    {(file.size / 1024).toFixed(2)} KB
                  </span>
                </li>
              )
            })}
          </ul>
        </section>
      )}

      {isProcessing && <LoadingSpinner />}

      <section className="upload-actions">
        {selectedFiles.length > 0 && (
          <>
            <Button
              onClick={handleDownloadFiles}
              disabled={selectedFiles.length === 0 || isProcessing}
            >
              {isProcessing ? 'Processing...' : 'Download Files'}
            </Button>
            <Button 
              onClick={handleClear} 
              variant="danger"
              disabled={isProcessing}
            >
              Clear Files
            </Button>
          </>
        )}
      </section>
    </section>
  )
}

