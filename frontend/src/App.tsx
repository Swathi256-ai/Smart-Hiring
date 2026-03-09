import { useState } from 'react'
import { FileUpload } from './components/molecules/FileUpload/FileUpload'
import { Header } from './components/molecules/Header/Header'
import { Container } from './components/atoms/Container/Container'
import './App.css'

function App() {
  const [error, setError] = useState<string | null>(null)

  const handleError = (errorMessage: string) => {
    setError(errorMessage)
  }

  return (
    <main className="app">
      <Header />
      <Container>
        <FileUpload onError={handleError} />
        {error && (
          <section className="error-message">
            <p>{error}</p>
          </section>
        )}
      </Container>
    </main>
  )
}

export default App

