import { useEffect, useRef, useState } from 'react'
import Papa from 'papaparse'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const verdicts = {
  POSITIVE: 'Avis positif',
  NEGATIVE: 'Avis négatif',
  INDETERMINE: 'À vérifier par un humain',
}

function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [apiStatus, setApiStatus] = useState('Vérification...')
  const [tab, setTab] = useState('single')
  const [rows, setRows] = useState([])
  const [fileName, setFileName] = useState('')
  const fileInput = useRef(null)

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then((health) => setApiStatus(`API prête · ${health.model}`))
      .catch(() => setApiStatus('API indisponible'))
  }, [])

  async function analyze() {
    if (!text.trim()) {
      setError('Saisissez un avis avant l’analyse.')
      setResult(null)
      return
    }

    setLoading(true)
    setError('')
    setResult(null)
    try {
      const response = await fetch(`${API_URL}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      const payload = await response.json()
      if (!response.ok) throw new Error(payload.detail || 'Erreur de l’API')
      setResult(payload)
    } catch (requestError) {
      setError(requestError.message === 'Failed to fetch'
        ? 'API injoignable. Lancez d’abord le serveur FastAPI.'
        : requestError.message)
    } finally {
      setLoading(false)
    }
  }

  function loadCsv(file) {
    if (!file) return
    setFileName(file.name)
    setRows([])
    setError('')

    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: async ({ data, meta }) => {
        if (!meta.fields?.includes('text')) {
          setError('Le fichier doit contenir une colonne nommée « text ».')
          return
        }

        setLoading(true)
        try {
          const analyzed = await Promise.all(data.map(async (row) => {
            try {
              const response = await fetch(`${API_URL}/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: String(row.text || '') }),
              })
              const payload = await response.json()
              return response.ok
                ? { ...row, verdict: verdicts[payload.label], confiance: payload.score }
                : { ...row, verdict: 'Erreur API', confiance: '' }
            } catch {
              return { ...row, verdict: 'API injoignable', confiance: '' }
            }
          }))
          setRows(analyzed)
        } finally {
          setLoading(false)
        }
      },
      error: () => setError('Impossible de lire le fichier CSV.'),
    })
  }

  function downloadCsv() {
    const csv = Papa.unparse(rows)
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'resultats-sentiment.csv'
    link.click()
    URL.revokeObjectURL(url)
  }

  const summary = rows.reduce((counts, row) => {
    counts[row.verdict] = (counts[row.verdict] || 0) + 1
    return counts
  }, {})

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">S</span>
          <div>
            <strong>Sentiment</strong>
            <span>Analyse client</span>
          </div>
        </div>
        <div className={`api-status ${apiStatus.includes('prête') ? 'ready' : ''}`}>
          <span />
          {apiStatus}
        </div>
      </header>

      <section className="workspace">
        <div className="heading">
          <p className="eyebrow">Analyse automatisée</p>
          <h1>Analysez vos avis clients</h1>
          <p>Identifiez les avis positifs, négatifs ou incertains en quelques secondes.</p>
        </div>

        <div className="tabs" role="tablist">
          <button className={tab === 'single' ? 'active' : ''} onClick={() => setTab('single')}>
            Un avis
          </button>
          <button className={tab === 'batch' ? 'active' : ''} onClick={() => setTab('batch')}>
            Fichier CSV
          </button>
        </div>

        {tab === 'single' ? (
          <div className="panel">
            <label htmlFor="review">Avis client</label>
            <textarea
              id="review"
              value={text}
              maxLength={2000}
              onChange={(event) => setText(event.target.value)}
              placeholder="Ex. Le produit est excellent et la livraison était très rapide..."
            />
            <div className="panel-footer">
              <span>{text.length} / 2000 caractères</span>
              <button className="primary" onClick={analyze} disabled={loading}>
                {loading ? 'Analyse...' : 'Analyser'}
              </button>
            </div>

            {error && <div className="alert error">{error}</div>}
            {result && (
              <div className={`result ${result.label.toLowerCase()}`}>
                <div>
                  <span>Verdict</span>
                  <strong>{verdicts[result.label]}</strong>
                </div>
                <div className="confidence">
                  <span>Confiance</span>
                  <strong>{Math.round(result.score * 100)}%</strong>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="panel">
            <input
              ref={fileInput}
              type="file"
              accept=".csv,text/csv"
              onChange={(event) => loadCsv(event.target.files[0])}
              hidden
            />
            <button
              className="dropzone"
              onClick={() => fileInput.current?.click()}
              type="button"
            >
              <span className="upload-icon">CSV</span>
              <strong>{fileName || 'Choisir un fichier CSV'}</strong>
              <small>Une colonne « text » est requise</small>
            </button>

            {error && <div className="alert error">{error}</div>}
            {rows.length > 0 && (
              <>
                <div className="summary">
                  {Object.entries(summary).map(([label, count]) => (
                    <div key={label}><strong>{count}</strong><span>{label}</span></div>
                  ))}
                </div>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        {Object.keys(rows[0]).map((column) => <th key={column}>{column}</th>)}
                      </tr>
                    </thead>
                    <tbody>
                      {rows.map((row, index) => (
                        <tr key={index}>
                          {Object.keys(row).map((column) => <td key={column}>{row[column]}</td>)}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <button className="primary download" onClick={downloadCsv}>Télécharger les résultats</button>
              </>
            )}
          </div>
        )}
      </section>
    </main>
  )
}

export default App
