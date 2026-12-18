
import {
    LayoutDashboard,
    Search,
    GitCompareArrows,
    Brain,
    Sparkles,
    Bookmark,
    History,
    Settings
} from 'lucide-react'

import type { AppScreen } from '../../types/navigation'
import type { LucideIcon } from 'lucide-react'
import './SecondaryNav.css'

interface SecondaryNavProps {
    activeScreen: AppScreen
    onNavigate: (screen: AppScreen) => void
    hasNewRecommendations: boolean
}

interface NavItem {
    id: AppScreen
    label: string
    icon: LucideIcon
}

const navigationItems: NavItem[] = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'search', label: 'Search', icon: Search },
    { id: 'comparison', label: 'Comparison', icon: GitCompareArrows },
    { id: 'analysis', label: 'Analysis', icon: Brain },
    { id: 'recommendations', label: 'Recommendations', icon: Sparkles },
    { id: 'saved', label: 'Saved', icon: Bookmark },
    { id: 'history', label: 'History', icon: History },
    { id: 'settings', label: 'Settings', icon: Settings }
]

export default function SecondaryNav({
    activeScreen,
    onNavigate,
    hasNewRecommendations
}: SecondaryNavProps) {
    return (
        <nav className="secondary-nav">
            <div className="nav-items">
                {navigationItems.map(item => {
                    const Icon = item.icon

                    const isActive = activeScreen === item.id
                    const showNotification =
                        item.id === 'recommendations' &&
                        hasNewRecommendations &&
                        !isActive

                    return (
                        <button
                            key={item.id}
                            className={[
                                'nav-item',
                                isActive ? 'active' : '',
                                showNotification ? 'has-new-recommendations' : ''
                            ].filter(Boolean).join(' ')}
                            onClick={() => onNavigate(item.id)}
                            title={item.label}
                        >
                            <Icon size={15} />
                            <span>{item.label}</span>

                            {showNotification && (
                                <span className="recommendation-notification" />
                            )}
                        </button>
                    )
                })}
            </div>
        </nav>
    )
}
