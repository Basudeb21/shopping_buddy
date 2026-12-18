
export type AppScreen =
    | 'dashboard'
    | 'search'
    | 'comparison'
    | 'analysis'
    | 'recommendations'
    | 'saved'
    | 'history'
    | 'settings'

export interface NavigationItem {
    id: AppScreen
    label: string
}
