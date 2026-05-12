import React from 'react'

export default function StatusBadge({ status, label }) {
    const variant =
        status === 'connected' ? 'success' :
            status === 'not connected' ? 'warning' :
                status === 'error' ? 'danger' : 'neutral'

    return (
        <span className={`badge ${variant}`}>
            <span className={`status-dot ${status}`} style={{ width: 6, height: 6 }}></span>
            {label || status}
        </span>
    )
}
