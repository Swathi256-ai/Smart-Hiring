import { Button } from '../../atoms/Button/Button'
import './ResultsDisplay.css'

interface ExtractionResult {
  names: string[]
  total_count: number
  message: string
  errors?: string[] | null
}

interface ResultsDisplayProps {
  results: ExtractionResult
  onReset: () => void
}

export const ResultsDisplay = ({ results, onReset }: ResultsDisplayProps) => {
  const handleDownloadCSV = () => {
    const csvContent = `Candidate Name\n${results.names.join('\n')}`
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'candidate_names.csv'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }

  return (
    <section className="results-display">
      <section className="results-header">
        <h2>Extraction Results</h2>
        <p className="results-summary">{results.message}</p>
        {results.errors && results.errors.length > 0 && (
          <section className="errors">
            <h3>Errors:</h3>
            <ul>
              {results.errors.map((error, index) => (
                <li key={index}>{error}</li>
              ))}
            </ul>
          </section>
        )}
      </section>

      <section className="results-actions">
        <Button onClick={handleDownloadCSV} variant="primary">
          Download CSV
        </Button>
        <Button onClick={onReset} variant="secondary">
          Extract More
        </Button>
      </section>

      <section className="names-list">
        <h3>Extracted Names ({results.total_count})</h3>
        <ul>
          {results.names.map((name, index) => (
            <li key={index}>{name}</li>
          ))}
        </ul>
      </section>
    </section>
  )
}

