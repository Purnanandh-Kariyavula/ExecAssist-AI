import React from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
    HiOutlineDocumentText,
    HiOutlineClock,
    HiOutlineLightningBolt,
} from 'react-icons/hi'

const navItems = [
    { path: '/', icon: HiOutlineDocumentText, label: 'Analyze Transcript' },
    { path: '/history', icon: HiOutlineClock, label: 'History' },
]

export default function Navbar({ agentName, virtualToken }) {
    const location = useLocation()

    return (
        <aside className="sidebar">
            <div className="sidebar-logo">
                <div className="logo-icon">
                    <HiOutlineLightningBolt />
                </div>
                <div>
                    <h1>ExecAssist AI</h1>
                    <span className="subtitle">Executive Assistant</span>
                </div>
            </div>

            {/* Agent info */}
            <div style={{
                padding: '0.75rem 1rem',
                margin: '0 0.75rem 0.5rem',
                borderRadius: 8,
                background: 'var(--bg-tertiary, rgba(99, 102, 241, 0.08))',
                border: '1px solid var(--border)',
            }}>
                <div style={{ fontSize: '0.8rem', fontWeight: 600, marginBottom: '0.25rem' }}>
                    {agentName}
                </div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)', fontFamily: 'monospace' }}>
                    {virtualToken}
                </div>
            </div>

            <nav className="sidebar-nav">
                <div className="nav-section-label">Tools</div>
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) =>
                            `nav-link ${isActive && location.pathname === item.path ? 'active' : ''}`
                        }
                        end={item.path === '/'}
                    >
                        <span className="nav-icon"><item.icon /></span>
                        {item.label}
                    </NavLink>
                ))}
            </nav>

        </aside>
    )
}
