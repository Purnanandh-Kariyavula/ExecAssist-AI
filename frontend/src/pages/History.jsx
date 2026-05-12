import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { HiOutlineClock, HiOutlineDocumentText, HiOutlineEye } from 'react-icons/hi'
import Modal from '../components/Modal'
import HighlightList from '../components/HighlightList'
import SyncTimeline from '../components/SyncTimeline'
import api from '../api/client'

export default function History() {
    const [meetings, setMeetings] = useState([])
    const [loading, setLoading] = useState(true)
    const [selected, setSelected] = useState(null)

    useEffect(() => {
        loadHistory()
    }, [])

    async function loadHistory() {
        try {
            const res = await api.getHistory(50)
            setMeetings(res.meetings || [])
        } catch (err) {
            console.error('History load error:', err)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div>
            <div className="page-header fade-in">
                <h2>Meeting History</h2>
                <p className="page-subtitle">Browse past meeting analyses and sync results</p>
            </div>

            <motion.div
                className="card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4 }}
            >
                {loading ? (
                    <div className="empty-state">
                        <div className="spinner"></div>
                        <p>Loading history...</p>
                    </div>
                ) : meetings.length === 0 ? (
                    <div className="empty-state">
                        <div className="empty-icon">📋</div>
                        <h3>No Meetings Yet</h3>
                        <p>Analyze your first meeting transcript to see results here.</p>
                    </div>
                ) : (
                    <table className="history-table">
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Summary</th>
                                <th>Purpose</th>
                                <th>Actions</th>
                                <th>Date</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {meetings.map((meeting, i) => (
                                <motion.tr
                                    key={meeting.id}
                                    initial={{ opacity: 0 }}
                                    animate={{ opacity: 1 }}
                                    transition={{ delay: i * 0.05 }}
                                    onClick={() => setSelected(meeting)}
                                >
                                    <td style={{ color: 'var(--text-muted)', fontWeight: 600 }}>{meeting.id}</td>
                                    <td className="summary-cell">{meeting.summary}</td>
                                    <td style={{ maxWidth: 200 }}>{meeting.purpose}</td>
                                    <td>
                                        <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
                                            {meeting.action_items?.length > 0 && (
                                                <span className="badge info">{meeting.action_items.length} tasks</span>
                                            )}
                                            {meeting.cancellations?.length > 0 && (
                                                <span className="badge danger">{meeting.cancellations.length} cancelled</span>
                                            )}
                                        </div>
                                    </td>
                                    <td style={{ color: 'var(--text-muted)', fontSize: '0.75rem', whiteSpace: 'nowrap' }}>
                                        {new Date(meeting.created_at).toLocaleDateString()}
                                    </td>
                                    <td>
                                        <button className="btn btn-ghost" onClick={(e) => { e.stopPropagation(); setSelected(meeting) }}>
                                            <HiOutlineEye />
                                        </button>
                                    </td>
                                </motion.tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </motion.div>

            {/* Detail Modal */}
            <Modal
                isOpen={!!selected}
                onClose={() => setSelected(null)}
                title={selected?.purpose || 'Meeting Details'}
            >
                {selected && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                        <div className="summary-box">
                            <h4>Summary</h4>
                            <p>{selected.summary}</p>
                        </div>

                        {selected.highlights?.length > 0 && (
                            <div>
                                <h4 style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.75rem' }}>
                                    Highlights
                                </h4>
                                <HighlightList highlights={selected.highlights} />
                            </div>
                        )}

                        {selected.sync_results?.actions?.length > 0 && (
                            <div>
                                <h4 style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.75rem' }}>
                                    Sync Actions
                                </h4>
                                <SyncTimeline actions={selected.sync_results.actions} />
                            </div>
                        )}

                        <button className="btn btn-secondary" onClick={() => setSelected(null)} style={{ alignSelf: 'flex-end', marginTop: 'var(--space-2)' }}>
                            Close
                        </button>
                    </div>
                )}
            </Modal>
        </div>
    )
}
