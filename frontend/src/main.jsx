import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'

const API = 'http://localhost:8000/api'

function App() {
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [metrics, setMetrics] = useState(null)
  const [offline, setOffline] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')
  const recogRef = useRef(null)

  const refreshMetrics = async () => {
    const res = await fetch(`${API}/metrics`)
    setMetrics(await res.json())
  }

  useEffect(() => {
    refreshMetrics().catch(() => {})
  }, [])

  const ask = async (q = question) => {
    if (!q.trim()) return
    setMessages((prev) => [...prev, { role: 'student', content: q }])
    setQuestion('')
    const res = await fetch(`${API}/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: q, top_k: 4 }),
    })
    const data = await res.json()
    setMessages((prev) => [...prev, { role: 'tutor', content: data.answer, source: data.source, stats: data }])

    if ('speechSynthesis' in window) {
      const utter = new SpeechSynthesisUtterance(data.answer)
      utter.rate = 0.92
      window.speechSynthesis.speak(utter)
    }
    refreshMetrics().catch(() => {})
  }

  const toggleOffline = async () => {
    const enabled = !offline
    setOffline(enabled)
    await fetch(`${API}/offline-mode`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ enabled }),
    })
    refreshMetrics().catch(() => {})
  }

  const startVoice = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      alert('Speech recognition not supported on this browser.')
      return
    }
    const recognition = new SpeechRecognition()
    recogRef.current = recognition
    recognition.lang = 'en-IN'
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript
      setQuestion(transcript)
      ask(transcript)
    }
    recognition.start()
  }

  const uploadPDF = async (file) => {
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch(`${API}/upload`, { method: 'POST', body: formData })
    const data = await res.json()
    setUploadStatus(`Indexed ${data.chunks_indexed} chunks across ${data.chapters_detected} chapters.`)
    refreshMetrics().catch(() => {})
  }

  return (
    <div className="min-h-screen p-6 md:p-10 text-slate-800">
      <div className="max-w-6xl mx-auto space-y-6">
        <header className="bg-white rounded-2xl p-6 shadow-sm border">
          <h1 className="text-3xl font-bold">LearnMate – AI Tutor for Every Student</h1>
          <p className="text-slate-600 mt-2">Low-bandwidth, context-pruned tutoring aligned to state board textbooks.</p>
        </header>

        <section className="grid md:grid-cols-2 gap-6">
          <div className="bg-white p-5 rounded-2xl border shadow-sm space-y-3">
            <h2 className="text-xl font-semibold">Upload Textbook</h2>
            <input type="file" accept="application/pdf" onChange={(e) => uploadPDF(e.target.files[0])} className="block w-full text-sm" />
            <p className="text-sm text-emerald-700">{uploadStatus}</p>
            <h3 className="font-medium">Offline Mode Status</h3>
            <button onClick={toggleOffline} className="px-4 py-2 bg-indigo-600 text-white rounded-lg">{offline ? 'Disable' : 'Enable'} Offline Mode</button>
          </div>

          <div className="bg-white p-5 rounded-2xl border shadow-sm">
            <h2 className="text-xl font-semibold mb-3">Admin Dashboard</h2>
            {metrics ? (
              <ul className="text-sm space-y-2">
                <li>Uploaded textbooks: <b>{metrics.uploaded_textbooks}</b></li>
                <li>Indexed chunks: <b>{metrics.indexed_chunks}</b></li>
                <li>Student queries: <b>{metrics.student_queries}</b></li>
                <li>Cached responses: <b>{metrics.cached_responses}</b></li>
                <li>Total tokens: <b>{metrics.total_tokens}</b></li>
                <li>Estimated API cost (INR): <b>{metrics.total_cost_inr}</b></li>
                <li>Avg token reduction: <b>{metrics.avg_token_reduction_percent}%</b></li>
              </ul>
            ) : <p>Loading metrics...</p>}
          </div>
        </section>

        <section className="bg-white p-5 rounded-2xl border shadow-sm">
          <h2 className="text-xl font-semibold mb-3">Ask Questions</h2>
          <div className="h-80 overflow-y-auto border rounded-lg p-3 bg-slate-50 space-y-3">
            {messages.map((m, idx) => (
              <div key={idx} className={`p-3 rounded-lg ${m.role === 'student' ? 'bg-blue-100 ml-10' : 'bg-emerald-100 mr-10'}`}>
                <p className="font-medium capitalize">{m.role}</p>
                <p>{m.content}</p>
                {m.source && (
                  <div className="mt-2 text-xs bg-white/70 p-2 rounded">
                    <p className="font-semibold">Source Context</p>
                    {m.source.map((s, i) => <p key={i}>• {s.chapter}, page {s.page}</p>)}
                    <p>Tokens: {m.stats.tokens_used} | Cost: ₹{m.stats.estimated_cost_inr} | Cache: {m.stats.cache_hit ? 'Yes' : 'No'}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
          <div className="flex gap-2 mt-3">
            <input value={question} onChange={(e) => setQuestion(e.target.value)} className="flex-1 border rounded-lg p-2" placeholder="Ask: What is photosynthesis?" />
            <button onClick={() => ask()} className="px-4 py-2 bg-green-600 text-white rounded-lg">Send</button>
            <button onClick={startVoice} className="px-4 py-2 bg-purple-600 text-white rounded-lg">🎤 Voice Tutor</button>
          </div>
        </section>

        <section className="bg-white p-5 rounded-2xl border shadow-sm">
          <h2 className="text-xl font-semibold mb-2">Architecture Visualization</h2>
          <pre className="text-sm bg-slate-900 text-green-300 p-3 rounded-lg overflow-x-auto">
Student → Question → Embedding → Vector Search → Context Pruning → LLM → Answer
          </pre>
        </section>
      </div>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)
