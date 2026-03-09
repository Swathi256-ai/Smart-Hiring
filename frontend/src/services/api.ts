import axios from 'axios'

const API_BASE_URL = '/api'

interface ExtractionResult {
  names: string[]
  total_count: number
  message: string
  errors?: string[] | null
}

export const extractCandidateNames = async (
  files: File[]
): Promise<ExtractionResult> => {
  const formData = new FormData()
  files.forEach(file => {
    formData.append('files', file)
  })

  try {
    const response = await axios.post<ExtractionResult>(
      `${API_BASE_URL}/extract-names`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    )

    return response.data
  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.detail || 'Failed to extract candidate names'
      )
    }
    throw error
  }
}

export interface ProcessFilesResponse {
  blob: Blob
  filename?: string
}

export const processFiles = async (files: File[]): Promise<ProcessFilesResponse> => {
  const formData = new FormData()
  files.forEach(file => {
    formData.append('files', file)
  })

  try {
    const response = await axios.post<Blob>(
      `${API_BASE_URL}/process-files`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        responseType: 'blob',
      }
    )

    // Extract filename from Content-Disposition header if available
    let filename: string | undefined
    const contentDisposition = response.headers['content-disposition']
    if (contentDisposition) {
      const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/)
      if (filenameMatch && filenameMatch[1]) {
        filename = filenameMatch[1].replace(/['"]/g, '')
      }
    }

    return {
      blob: response.data,
      filename,
    }
  } catch (error) {
    if (axios.isAxiosError(error)) {
      // Try to extract error message from blob response if available
      if (error.response?.data instanceof Blob) {
        try {
          const text = await error.response.data.text()
          const json = JSON.parse(text)
          throw new Error(json.detail || json.message || 'Failed to process files')
        } catch {
          throw new Error('Failed to process files')
        }
      }
      throw new Error(
        error.response?.data?.detail || error.message || 'Failed to process files'
      )
    }
    throw error
  }
}

