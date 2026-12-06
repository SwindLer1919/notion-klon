import { useEffect, useState } from 'react'

// 1. adım: frontend'in backend'e proxy üzerinden ulaşabildiğini gösteren geçici ekran.
function App() {
  const [status, setStatus] = useState('kontrol ediliyor…')

  useEffect(() => {
    fetch('/api/health')
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(res.statusText))))
      .then((data) => setStatus(data.status))
      .catch(() => setStatus('ulaşılamadı'))
  }, [])

  return (
    <main style={{ padding: '4rem', maxWidth: 720, margin: '0 auto' }}>
      <h1>Notion Klonu</h1>
      <p>
        Backend durumu: <strong data-testid="backend-status">{status}</strong>
      </p>
    </main>
  )
}

export default App
