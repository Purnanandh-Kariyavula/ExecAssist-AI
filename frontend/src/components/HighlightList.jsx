import React from 'react'
import { motion } from 'framer-motion'

export default function HighlightList({ highlights = [] }) {
    if (!highlights.length) return null

    return (
        <ul className="highlights-list">
            {highlights.map((text, i) => (
                <motion.li
                    key={i}
                    className="highlight-item"
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: i * 0.06 }}
                >
                    <span className="highlight-bullet"></span>
                    <span className="highlight-text">{text}</span>
                </motion.li>
            ))}
        </ul>
    )
}
