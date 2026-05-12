import React from 'react'
import { motion } from 'framer-motion'
import { FiUser, FiCalendar, FiFlag, FiTag } from 'react-icons/fi'

export default function ActionItemCard({ item, index = 0 }) {
    return (
        <motion.div
            className="action-item-card"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.3, delay: index * 0.08 }}
        >
            <div className={`item-indicator ${item.priority}`}></div>
            <div className="item-body">
                <div className="item-description">{item.description}</div>
                <div className="item-meta">
                    <span className="meta-tag">
                        <FiUser size={12} />
                        {item.assignee || 'Unassigned'}
                    </span>
                    {item.due_date && (
                        <span className="meta-tag">
                            <FiCalendar size={12} />
                            {item.due_date}
                        </span>
                    )}
                    <span className="meta-tag">
                        <FiFlag size={12} />
                        <span className={`priority-badge badge ${item.priority}`}>{item.priority}</span>
                    </span>
                    {item.category && (
                        <span className="meta-tag">
                            <FiTag size={12} />
                            {item.category}
                        </span>
                    )}
                </div>
            </div>
        </motion.div>
    )
}
