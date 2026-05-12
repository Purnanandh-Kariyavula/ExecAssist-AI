import React, { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
    HiOutlineLightningBolt,
    HiOutlineClipboardCheck,
    HiOutlineTrash,
    HiOutlineArrowLeft,
} from 'react-icons/hi'
import { FiCpu, FiChevronDown, FiChevronUp } from 'react-icons/fi'
import ActionItemCard from '../components/ActionItemCard'
import HighlightList from '../components/HighlightList'
import SyncTimeline from '../components/SyncTimeline'

export default function Results() {
    const location = useLocation()
    const navigate = useNavigate()
    const result = location.state?.result
    const [showThoughts, setShowThoughts] = useState(false)

    if (!result) {
        return (
            <div>
                <div className="page-header">
                    <h2>No Results</h2>
                    <p className="page-subtitle">Please analyze a transcript first.</p>
                </div>
                <button className="btn btn-primary" onClick={() => navigate('/transcript')}>
                    <HiOutlineArrowLeft /> Go to Transcript Input
                </button>
            </div>
        )
    }

    const { summary, purpose, highlights, action_items, cancellations, sync_results, thoughts, is_agentic } = result

    return (
        <div>
            <div className="page-header fade-in" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <h2>Analysis Results</h2>
                    <p className="page-subtitle">{purpose}</p>
                </div>
                <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
                    {is_agentic && (
                        <span className="badge success" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                            <FiCpu size={12} /> Agent Mode
                        </span>
                    )}
                    <button className="btn btn-secondary" onClick={() => navigate('/transcript')}>
                        <HiOutlineArrowLeft /> New Analysis
                    </button>
                </div>
            </div>

            {/* Summary */}
            <motion.div
                className="card results-full-width"
                style={{ marginBottom: 'var(--space-6)' }}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4 }}
            >
                <div className="summary-box">
                    <h4>Meeting Summary</h4>
                    <p>{summary}</p>
                </div>
            </motion.div>

            {/* Agent Reasoning — collapsible */}
            {thoughts && thoughts.length > 0 && (
                <motion.div
                    className="card"
                    style={{ marginBottom: 'var(--space-6)' }}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.05 }}
                >
                    <div
                        className="card-header"
                        style={{ cursor: 'pointer', userSelect: 'none' }}
                        onClick={() => setShowThoughts(!showThoughts)}
                    >
                        <span className="card-title" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <FiCpu /> Agent Reasoning
                        </span>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
                            <span className="badge info">{thoughts.length} steps</span>
                            {showThoughts ? <FiChevronUp /> : <FiChevronDown />}
                        </div>
                    </div>
                    {showThoughts && (
                        <div className="agent-thoughts">
                            {thoughts.map((thought, i) => (
                                <motion.div
                                    key={i}
                                    className="thought-step"
                                    initial={{ opacity: 0, x: -10 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ duration: 0.2, delay: i * 0.04 }}
                                >
                                    <div className="thought-step-number">{thought.step}</div>
                                    <div className="thought-content">
                                        <div className="thought-text">{thought.thought}</div>
                                        <div className="thought-action">
                                            <code>{thought.action}</code>
                                        </div>
                                        {thought.result && (
                                            <div className="thought-result">{thought.result}</div>
                                        )}
                                    </div>
                                </motion.div>
                            ))}
                        </div>
                    )}
                </motion.div>
            )}

            <div className="results-grid">
                {/* Highlights */}
                <motion.div
                    className="card"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.1 }}
                >
                    <div className="card-header">
                        <span className="card-title">
                            <HiOutlineLightningBolt /> Key Highlights
                        </span>
                        <span className="badge info">{highlights.length}</span>
                    </div>
                    <HighlightList highlights={highlights} />
                </motion.div>

                {/* Sync Timeline */}
                <motion.div
                    className="card"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.2 }}
                >
                    <div className="card-header">
                        <span className="card-title">
                            <HiOutlineLightningBolt /> Sync Activity
                        </span>
                        <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
                            {sync_results?.jira_tasks_created > 0 && (
                                <span className="badge success">+{sync_results.jira_tasks_created} Jira</span>
                            )}
                            {sync_results?.jira_tasks_deleted > 0 && (
                                <span className="badge danger">-{sync_results.jira_tasks_deleted} Jira</span>
                            )}
                            {sync_results?.calendar_events_created > 0 && (
                                <span className="badge success">+{sync_results.calendar_events_created} Cal</span>
                            )}
                        </div>
                    </div>
                    <SyncTimeline actions={sync_results?.actions || []} />
                </motion.div>

                {/* Action Items */}
                <motion.div
                    className="card"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.3 }}
                >
                    <div className="card-header">
                        <span className="card-title">
                            <HiOutlineClipboardCheck /> Action Items
                        </span>
                        <span className="badge info">{action_items.length} tasks</span>
                    </div>
                    <div className="action-items-list">
                        {action_items.map((item, i) => (
                            <ActionItemCard key={i} item={item} index={i} />
                        ))}
                    </div>
                </motion.div>

                {/* Cancellations */}
                {cancellations?.length > 0 && (
                    <motion.div
                        className="card"
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.4, delay: 0.4 }}
                    >
                        <div className="card-header">
                            <span className="card-title">
                                <HiOutlineTrash /> Cancellations
                            </span>
                            <span className="badge danger">{cancellations.length}</span>
                        </div>
                        <div className="action-items-list">
                            {cancellations.map((item, i) => (
                                <motion.div
                                    key={i}
                                    className="action-item-card"
                                    initial={{ opacity: 0, x: -20 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ duration: 0.3, delay: i * 0.08 }}
                                >
                                    <div className="item-indicator" style={{ background: 'var(--danger)' }}></div>
                                    <div className="item-body">
                                        <div className="item-description">{item.description}</div>
                                        {item.reason && (
                                            <div className="item-meta">
                                                <span className="meta-tag" style={{ color: 'var(--text-secondary)' }}>
                                                    Reason: {item.reason}
                                                </span>
                                            </div>
                                        )}
                                    </div>
                                </motion.div>
                            ))}
                        </div>
                    </motion.div>
                )}
            </div>
        </div>
    )
}
