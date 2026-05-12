import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
    HiOutlineDocumentText,
    HiOutlineLightningBolt,
    HiOutlineClipboardCheck,
    HiOutlineTrash,
    HiOutlineCalendar,
} from 'react-icons/hi'
import { SiJira } from 'react-icons/si'
import { FiCalendar } from 'react-icons/fi'
import StatusBadge from '../components/StatusBadge'
import api from '../api/client'

export default function Dashboard({ integrationStatus }) {
    const [jiraTasks, setJiraTasks] = useState([])
    const [calendarEvents, setCalendarEvents] = useState([])
    const [history, setHistory] = useState([])
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        loadDashboardData()
    }, [])

    async function loadDashboardData() {
        try {
            const [jiraRes, calRes, histRes] = await Promise.all([
                api.getJiraTasks(),
                api.getCalendarEvents(),
                api.getHistory(5),
            ])
            setJiraTasks(jiraRes.tasks || [])
            setCalendarEvents(calRes.events || [])
            setHistory(histRes.meetings || [])
        } catch (err) {
            console.error('Dashboard load error:', err)
        } finally {
            setLoading(false)
        }
    }

    const stats = [
        {
            icon: HiOutlineDocumentText,
            value: history.length,
            label: 'Meetings Analyzed',
            color: 'purple',
        },
        {
            icon: HiOutlineClipboardCheck,
            value: jiraTasks.length,
            label: 'Active Jira Tasks',
            color: 'blue',
        },
        {
            icon: HiOutlineCalendar,
            value: calendarEvents.length,
            label: 'Upcoming Events',
            color: 'green',
        },
        {
            icon: HiOutlineLightningBolt,
            value: [integrationStatus?.jira, integrationStatus?.calendar, integrationStatus?.ai].filter(s => s?.configured).length + '/3',
            label: 'Connected Services',
            color: 'orange',
        },
    ]

    return (
        <div>
            <div className="page-header fade-in">
                <h2>Dashboard</h2>
                <p className="page-subtitle">Overview of your executive assistant activity</p>
            </div>

            {/* Stats Grid */}
            <div className="stats-grid">
                {stats.map((stat, i) => (
                    <motion.div
                        key={stat.label}
                        className="stat-card"
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.4, delay: i * 0.1 }}
                    >
                        <div className={`stat-icon ${stat.color}`}>
                            <stat.icon />
                        </div>
                        <div className="stat-info">
                            <h3>{stat.value}</h3>
                            <p>{stat.label}</p>
                        </div>
                    </motion.div>
                ))}
            </div>

            {/* Connection Status */}
            <motion.div
                className="card fade-in-delay-2"
                style={{ marginBottom: 'var(--space-6)' }}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: 0.4 }}
            >
                <div className="card-header">
                    <span className="card-title">
                        <HiOutlineLightningBolt /> Integration Status
                    </span>
                </div>
                <div className="connection-cards">
                    <div className="connection-card">
                        <SiJira size={18} color="#4c9aff" />
                        <div>
                            <div className="service-name">Jira</div>
                            <div className="service-status">{integrationStatus?.jira?.domain || 'Not configured'}</div>
                        </div>
                        <StatusBadge
                            status={integrationStatus?.jira?.status || 'not connected'}
                            label={integrationStatus?.jira?.status || 'not connected'}
                        />
                    </div>
                    <div className="connection-card">
                        <FiCalendar size={18} color="var(--success)" />
                        <div>
                            <div className="service-name">Google Calendar</div>
                            <div className="service-status">Primary Calendar</div>
                        </div>
                        <StatusBadge
                            status={integrationStatus?.calendar?.status || 'not connected'}
                            label={integrationStatus?.calendar?.status || 'not connected'}
                        />
                    </div>
                    <div className="connection-card">
                        <HiOutlineLightningBolt size={18} color="var(--accent-primary)" />
                        <div>
                            <div className="service-name">AI Engine</div>
                            <div className="service-status">{integrationStatus?.ai?.model || 'gemini-2.0-flash'}</div>
                        </div>
                        <StatusBadge
                            status={integrationStatus?.ai?.status || 'not connected'}
                            label={integrationStatus?.ai?.status || 'not connected'}
                        />
                    </div>
                </div>
            </motion.div>

            {/* Jira Tasks & Calendar Events */}
            <div className="dashboard-grid">
                <motion.div
                    className="card"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.5 }}
                >
                    <div className="card-header">
                        <span className="card-title"><SiJira size={16} color="#4c9aff" /> Jira Backlog</span>
                        <span className="badge info">{jiraTasks.length} tasks</span>
                    </div>
                    {jiraTasks.length ? (
                        <div className="action-items-list">
                            {jiraTasks.slice(0, 5).map((task) => (
                                <div key={task.key} className="action-item-card" style={{ cursor: 'pointer' }}>
                                    <div className={`item-indicator ${task.priority}`}></div>
                                    <div className="item-body">
                                        <div className="item-description">{task.summary}</div>
                                        <div className="item-meta">
                                            <span className="meta-tag">{task.key}</span>
                                            <span className={`badge ${task.status === 'In Progress' ? 'info' : 'neutral'}`}>
                                                {task.status}
                                            </span>
                                            <span className="meta-tag">{task.assignee}</span>
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="empty-state" style={{ padding: '2rem' }}>
                            <p>No tasks found</p>
                        </div>
                    )}
                </motion.div>

                <motion.div
                    className="card"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.4, delay: 0.6 }}
                >
                    <div className="card-header">
                        <span className="card-title"><FiCalendar color="var(--success)" /> Upcoming Events</span>
                        <span className="badge success">{calendarEvents.length} events</span>
                    </div>
                    {calendarEvents.length ? (
                        <div className="action-items-list">
                            {calendarEvents.slice(0, 5).map((event, i) => (
                                <div key={event.id || i} className="highlight-item">
                                    <span className="highlight-bullet"></span>
                                    <div>
                                        <div style={{ fontWeight: 600, fontSize: '0.875rem', marginBottom: '0.25rem' }}>
                                            {event.title}
                                        </div>
                                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                            {new Date(event.start).toLocaleString()}
                                        </div>
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="empty-state" style={{ padding: '2rem' }}>
                            <p>No upcoming events</p>
                        </div>
                    )}
                </motion.div>
            </div>
        </div>
    )
}
