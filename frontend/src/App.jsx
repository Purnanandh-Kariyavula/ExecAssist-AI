import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar'
import TranscriptInput from './pages/TranscriptInput'
import Results from './pages/Results'
import History from './pages/History'
import LoadingSpinner from './components/LoadingSpinner'
import { setToken } from './api/client'

export default function App() {
    const [virtualToken, setVirtualToken] = useState('')
    const [agentName, setAgentName] = useState('')
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)

    useEffect(() => {
        async function autoLogin() {
            try {
                // 1. Get virtual token from backend .env
                const configRes = await fetch('/api/config')
                if (!configRes.ok) throw new Error('Failed to load backend config')
                const { virtualToken: vt } = await configRes.json()

                if (!vt) throw new Error('VIRTUAL_TOKEN missing in backend .env')

                // 2. Verify with gateway to get agent name
                const verifyRes = await fetch('/api/gateway/verify', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ virtualToken: vt }),
                })

                if (!verifyRes.ok) {
                    const data = await verifyRes.json().catch(() => ({}))
                    throw new Error(data.error || 'Invalid virtual token or Gateway unreachable')
                }
                
                const data = await verifyRes.json()
                
                setVirtualToken(vt)
                setAgentName(data.name || 'Agent')
                setToken(vt)
            } catch (err) {
                setError(err.message)
            } finally {
                setLoading(false)
            }
        }
        autoLogin()
    }, [])

    if (loading) {
        return (
            <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div className="card">
                    <LoadingSpinner text="Connecting to Agent..." />
                </div>
            </div>
        )
    }

    if (error) {
        return (
            <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div className="card" style={{ textAlign: 'center', padding: '2rem' }}>
                    <div className="stat-icon danger" style={{ margin: '0 auto 1rem', fontSize: '2rem' }}>⚠️</div>
                    <h2 style={{ marginBottom: '1rem' }}>Connection Error</h2>
                    <p style={{ color: 'var(--danger)' }}>{error}</p>
                    <p style={{ marginTop: '1rem', color: 'var(--text-muted)' }}>Make sure both the Python backend and IAM Gateway are running.</p>
                </div>
            </div>
        )
    }

    return (
        <Router>
            <div className="app-layout">
                <Navbar agentName={agentName} virtualToken={virtualToken} />
                <main className="main-content">
                    <Routes>
                        <Route path="/" element={<TranscriptInput />} />
                        <Route path="/results" element={<Results />} />
                        <Route path="/history" element={<History />} />
                        <Route path="*" element={<Navigate to="/" replace />} />
                    </Routes>
                </main>
            </div>
        </Router>
    )
}
