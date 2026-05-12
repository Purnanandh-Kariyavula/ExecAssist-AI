import React from 'react'
import { motion } from 'framer-motion'
import { SiJira } from 'react-icons/si'
import { FiCalendar, FiCheck, FiX, FiMinus, FiSearch } from 'react-icons/fi'

const statusConfig = {
    success: { icon: FiCheck, badge: 'success' },
    denied: { icon: FiX, badge: 'danger' },
    error: { icon: FiX, badge: 'danger' },
    failed: { icon: FiX, badge: 'danger' },
    skipped: { icon: FiMinus, badge: 'neutral' },
}

const actionVerbs = {
    created: 'Created',
    updated: 'Updated',
    deleted: 'Deleted',
    searched: 'Searched',
}

export default function SyncTimeline({ actions = [] }) {
    if (!actions.length) {
        return (
            <div className="empty-state" style={{ padding: '2rem' }}>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>No sync actions yet</p>
            </div>
        )
    }

    return (
        <div className="sync-timeline">
            {actions.map((action, i) => {
                const { icon: StatusIcon, badge } = statusConfig[action.status] || statusConfig.success
                const ServiceIcon = action.service === 'jira' ? SiJira : FiCalendar
                const isSearch = action.action === 'searched'

                return (
                    <motion.div
                        key={i}
                        className="sync-action"
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ duration: 0.25, delay: i * 0.06 }}
                    >
                        <div className={`sync-service-icon ${action.service}`}>
                            {isSearch ? <FiSearch /> : <ServiceIcon />}
                        </div>
                        <span className="sync-text">
                            <strong>{actionVerbs[action.action] || action.action}</strong> — {action.item}
                            {action.detail && (
                                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginLeft: '0.5rem' }}>
                                    ({action.detail})
                                </span>
                            )}
                        </span>
                        <span className={`badge ${badge} sync-status-badge`}>
                            <StatusIcon size={10} />
                            {action.status}
                        </span>
                    </motion.div>
                )
            })}
        </div>
    )
}
