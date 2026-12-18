
import { useState } from 'react'
import {
    Search,
    GitCompareArrows,
    Brain,
    Clock3,
    Trash2,
} from 'lucide-react'

import './HistoryPage.css'

interface HistoryItem {
    id: number
    title: string
    description: string
    type: 'search' | 'comparison' | 'analysis'
    date: string
}

const initialHistory: HistoryItem[] = [
    {
        id: 1,
        title: 'Wireless headphones under ₹5000',
        description: 'Found 4 matching products across shopping platforms.',
        type: 'search',
        date: 'Today, 10:42 AM',
    },
    {
        id: 2,
        title: 'Headphone product comparison',
        description: 'Compared Sony, JBL and boAt headphones.',
        type: 'comparison',
        date: 'Today, 10:48 AM',
    },
    {
        id: 3,
        title: 'AI headphone analysis',
        description: 'Generated product insights and buying recommendations.',
        type: 'analysis',
        date: 'Today, 10:52 AM',
    },
    {
        id: 4,
        title: 'Budget mechanical keyboard',
        description: 'Searched for mechanical keyboards under ₹3000.',
        type: 'search',
        date: 'Yesterday, 6:20 PM',
    },
    {
        id: 5,
        title: 'Laptop comparison',
        description: 'Compared available laptop options.',
        type: 'comparison',
        date: 'Yesterday, 5:15 PM',
    },
]

export default function HistoryPage() {
    const [history, setHistory] = useState(initialHistory)

    const clearHistory = () => {
        setHistory([])
    }

    const getIcon = (type: HistoryItem['type']) => {
        switch (type) {
            case 'search':
                return <Search size={16} />
            case 'comparison':
                return <GitCompareArrows size={16} />
            case 'analysis':
                return <Brain size={16} />
        }
    }

    return (
        <div className="page-container history-page">
            <div className="page-heading">
                <div>
                    <h2>Activity History</h2>
                    <p>Your previous searches, comparisons and AI analyses</p>
                </div>

                {history.length > 0 && (
                    <button
                        className="clear-history-button"
                        onClick={clearHistory}
                    >
                        <Trash2 size={13} />
                        Clear History
                    </button>
                )}
            </div>

            {history.length > 0 ? (
                <div className="history-list">
                    {history.map((item) => (
                        <div className="history-item" key={item.id}>
                            <div className={`history-icon ${item.type}`}>
                                {getIcon(item.type)}
                            </div>

                            <div className="history-content">
                                <div className="history-title-row">
                                    <h3>{item.title}</h3>

                                    <span className={`history-type ${item.type}`}>
                                        {item.type}
                                    </span>
                                </div>

                                <p>{item.description}</p>

                                <div className="history-date">
                                    <Clock3 size={11} />
                                    {item.date}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="history-empty-state">
                    <Clock3 size={30} />
                    <h3>No activity history</h3>
                    <p>Your shopping activity will appear here.</p>
                </div>
            )}
        </div>
    )
}
