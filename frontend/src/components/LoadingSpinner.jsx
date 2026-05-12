import React from 'react'

export default function LoadingSpinner({ text = 'Processing...' }) {
    return (
        <div className="spinner-overlay">
            <div className="spinner"></div>
            <p className="spinner-text">{text}</p>
        </div>
    )
}
