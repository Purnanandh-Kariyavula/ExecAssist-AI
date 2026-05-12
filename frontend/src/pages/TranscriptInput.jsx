import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { HiOutlineDocumentText, HiOutlineLightningBolt, HiOutlineUpload } from 'react-icons/hi'
import LoadingSpinner from '../components/LoadingSpinner'
import api from '../api/client'

const SAMPLE_TRANSCRIPT = `Meeting: MBA Project Sprint Planning
Date: February 17, 2026
Attendees: Purnanandh (Tech Lead), Ravi (Backend Dev), Priya (Frontend Dev), Ananya (QA)

Purnanandh: Alright team, let's go through this sprint. We have three major deliverables coming up. First — Ravi, the user authentication API. Can you have that done by February 24, 2026?

Ravi: Yes, I'll implement the JWT authentication endpoints with refresh tokens. I'll also write the unit tests. Due date February 24th works.

Purnanandh: Great. Priya, the dashboard redesign — we need the new analytics widgets and the real-time notification panel. Can you target February 28, 2026?

Priya: Absolutely. I'll build the chart components first and then integrate the WebSocket notifications. February 28th deadline is fine.

Purnanandh: Perfect. Ananya, I need you to set up the CI/CD pipeline with automated testing by March 3, 2026. Include both unit tests and integration tests in the pipeline.

Ananya: Got it. I'll use GitHub Actions and set up staging deployment as well.

Purnanandh: Also, we have a Sprint Review meeting scheduled for March 5, 2026 at 2:00 PM. Everyone needs to attend with their demo ready.

Ravi: One question — should I still work on the legacy XML export feature? We discussed it last sprint.

Purnanandh: Actually no, let's cancel the XML export feature. We're moving to JSON-only. Nobody uses XML exports anymore. Also cancel the old user migration script — we finished that manually last week.

Priya: Makes sense. One more thing — we need a Design Review meeting on February 21, 2026 at 11:00 AM to finalize the dashboard mockups before I start coding.

Purnanandh: Good idea. Let's book that. And Ravi, please create API documentation on Swagger by March 1, 2026.

Ravi: Will do.

Purnanandh: Great sprint plan everyone. Let's execute!`

export default function TranscriptInput() {
    const navigate = useNavigate()
    const [transcript, setTranscript] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)

    async function handleAnalyze() {
        if (!transcript.trim() || transcript.trim().length < 10) {
            setError('Please enter a transcript with at least 10 characters.')
            return
        }

        setLoading(true)
        setError(null)

        try {
            const result = await api.analyzeTranscript(transcript)
            // Navigate to results page with the analysis data
            navigate('/results', { state: { result } })
        } catch (err) {
            setError(err.message || 'Failed to analyze transcript. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    function handleLoadSample() {
        setTranscript(SAMPLE_TRANSCRIPT)
        setError(null)
    }

    function handleFileUpload(e) {
        const file = e.target.files[0]
        if (file) {
            const reader = new FileReader()
            reader.onload = (event) => {
                setTranscript(event.target.result)
                setError(null)
            }
            reader.readAsText(file)
        }
    }

    if (loading) {
        return (
            <div>
                <div className="page-header fade-in">
                    <h2>Analyzing Transcript</h2>
                    <p className="page-subtitle">AI is processing your meeting transcript...</p>
                </div>
                <div className="card">
                    <LoadingSpinner text="Extracting insights, identifying action items, and syncing with Jira & Calendar..." />
                </div>
            </div>
        )
    }

    return (
        <div>
            <div className="page-header fade-in">
                <h2>Analyze Transcript</h2>
                <p className="page-subtitle">Paste your meeting transcript below to extract action items and sync with your tools</p>
            </div>

            <motion.div
                className="card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4 }}
            >
                {error && (
                    <div className="badge danger" style={{ marginBottom: 'var(--space-4)', padding: '0.5rem 1rem', fontSize: '0.875rem' }}>
                        {error}
                    </div>
                )}

                <div className="textarea-container">
                    <textarea
                        className="textarea"
                        placeholder="Paste your meeting transcript here...&#10;&#10;Tip: Include attendee names, action items, and dates for best results."
                        value={transcript}
                        onChange={(e) => setTranscript(e.target.value)}
                    />
                    <span className="char-count">{transcript.length.toLocaleString()} characters</span>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-3)', marginTop: 'var(--space-5)', flexWrap: 'wrap' }}>
                    <button
                        className="btn btn-primary btn-lg"
                        onClick={handleAnalyze}
                        disabled={!transcript.trim()}
                    >
                        <HiOutlineLightningBolt />
                        Analyze & Sync
                    </button>

                    <button className="btn btn-secondary" onClick={handleLoadSample}>
                        <HiOutlineDocumentText />
                        Load Sample Transcript
                    </button>

                    <label className="btn btn-ghost" style={{ cursor: 'pointer' }}>
                        <HiOutlineUpload />
                        Upload .txt File
                        <input
                            type="file"
                            accept=".txt,.md,.text"
                            style={{ display: 'none' }}
                            onChange={handleFileUpload}
                        />
                    </label>
                </div>
            </motion.div>

            {/* Feature Hints */}
            <div className="stats-grid" style={{ marginTop: 'var(--space-6)' }}>
                {[
                    { icon: '🧠', title: 'AI Summary', desc: 'Get a concise overview with key highlights' },
                    { icon: '📋', title: 'Jira Sync', desc: 'Auto-create tasks from action items' },
                    { icon: '📅', title: 'Calendar Sync', desc: 'Add deadlines to your calendar' },
                    { icon: '🗑️', title: 'Smart Cleanup', desc: 'Auto-remove cancelled tasks' },
                ].map((hint, i) => (
                    <motion.div
                        key={hint.title}
                        className="stat-card"
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.3, delay: 0.2 + i * 0.1 }}
                    >
                        <div className="stat-icon purple" style={{ fontSize: '1.5rem' }}>{hint.icon}</div>
                        <div className="stat-info">
                            <h3 style={{ fontSize: '1rem' }}>{hint.title}</h3>
                            <p>{hint.desc}</p>
                        </div>
                    </motion.div>
                ))}
            </div>
        </div>
    )
}
