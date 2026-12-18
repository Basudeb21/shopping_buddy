
import { useEffect, useRef, useState } from 'react'
import { X, Minus, Square, Sparkles, Loader2 } from 'lucide-react'

import type { AppScreen } from './types/navigation'
import type { RecommendationResult } from './types/recommendation'
import RecommendationsPage from './pages/RecommendationsPage'
import MainWindow, {
  type ConversationMessage,
  type SystemActivity,
} from './components/dashboard/MainWindow'

import SecondaryNav from './components/layout/SecondaryNav'

import SearchPage from './pages/SearchPage'
import ComparisonPage from './pages/ComparisonPage'
import AnalysisPage from './pages/AnalysisPage'
import SavedPage from './pages/SavedPage'
import HistoryPage from './pages/HistoryPage'
import SettingsPage from './pages/SettingsPage'

import './App.css'

type RequirementCheck = {
  status: string
  requested?: unknown
  actual?: unknown
  explanation?: string
}

type BackendProduct = {
  platform: string
  product_id?: string | null
  title: string
  brand?: string | null
  model?: string | null
  description?: string | null
  price: number | string
  original_price?: number | string | null
  currency?: string
  rating?: number | null
  review_count?: number | null
  seller?: string | null
  availability?: string | null
  delivery_charge?: number | string | null
  product_url: string
  image_url?: string | null
  attributes?: Record<string, unknown>
  matching?: {
    status?: string
    match_score?: number
    confidence?: number
    checks?: Record<string, RequirementCheck>
  }
}

const WEBSOCKET_URL = 'ws://127.0.0.1:8000/ws'

function App() {
  const [activeScreen, setActiveScreen] = useState<AppScreen>('dashboard')
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<ConversationMessage[]>([])
  const [products, setProducts] = useState<BackendProduct[]>([])
  const [activities, setActivities] = useState<SystemActivity[]>([])

  // AI RECOMMENDATIONS
  const [recommendations, setRecommendations] =
    useState<RecommendationResult | null>(null)

  const [recommendationsLoading, setRecommendationsLoading] =
    useState(false)

  const [hasNewRecommendations, setHasNewRecommendations] =
    useState(false)

  const [recommendationsError, setRecommendationsError] =
    useState<string | null>(null)

  const [connected, setConnected] = useState(false)
  const [processing, setProcessing] = useState(false)
  const [awaitingAnswer, setAwaitingAnswer] = useState(false)

  const wsRef = useRef<WebSocket | null>(null)

  // =========================================
  // ADD CHAT MESSAGE
  // =========================================

  const addMessage = (
    sender: 'user' | 'assistant',
    text: string
  ) => {
    setMessages(prev => [
      ...prev,
      {
        id: Date.now() + Math.random(),
        sender,
        message: text,
        time: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
        }),
      },
    ])
  }

  // =========================================
  // ADD SYSTEM ACTIVITY
  // =========================================

  const addActivity = (
    title: string,
    description: string,
    status: SystemActivity['status'] = 'completed'
  ) => {
    setActivities(prev => [
      {
        id: Date.now() + Math.random(),
        title,
        description,
        status,
        time: new Date().toLocaleTimeString([], {
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
        }),
      },
      ...prev,
    ].slice(0, 30))
  }

  // =========================================
  // WEBSOCKET CONNECTION
  // =========================================

  useEffect(() => {
    let reconnectTimeout: ReturnType<typeof setTimeout> | undefined
    let shouldReconnect = true

    const connectWebSocket = () => {
      if (!shouldReconnect) return

      const ws = new WebSocket(WEBSOCKET_URL)

      wsRef.current = ws

      ws.onopen = () => {
        setConnected(true)

        addActivity(
          'Backend Connected',
          'Shopping Buddy backend connection established.'
        )

        console.log('Shopping Buddy backend connected.')
      }

      ws.onmessage = (event) => {
        let data: any

        try {
          data = JSON.parse(event.data)
        } catch (error) {
          console.error('Invalid backend response:', error)
          return
        }

        console.log('Backend event:', data)

        switch (data.type) {

          // CONNECTION
          case 'connection':
            addActivity(
              'WebSocket Connected',
              data.message || 'Backend WebSocket connection established.'
            )
            break

          // STATUS
          case 'status':
            addMessage('assistant', data.message)

            addActivity(
              'Processing Requirements',
              data.message,
              'running'
            )
            break

          // REQUIREMENT QUESTION
          case 'question':
            addMessage('assistant', data.question)

            addActivity(
              'Requirement Question',
              data.question
            )

            setAwaitingAnswer(true)
            break

          // VALIDATION ERROR
          case 'validation_error':
            addMessage('assistant', data.message)

            addActivity(
              'Answer Validation Failed',
              data.message,
              'failed'
            )

            setAwaitingAnswer(true)
            break

          // BACKEND ERROR
          case 'error':
            addMessage(
              'assistant',
              data.message || 'Something went wrong.'
            )

            addActivity(
              'Workflow Error',
              data.message || 'Something went wrong.',
              'failed'
            )

            setProcessing(false)
            setAwaitingAnswer(false)
            break

          // REQUIREMENTS COMPLETED
          case 'metadata_ready':
            addMessage(
              'assistant',
              'Your requirements are ready. Starting product research...'
            )

            addActivity(
              'Requirements Completed',
              'Shopping requirements successfully collected.'
            )

            setAwaitingAnswer(false)
            break

          // SEARCH QUERIES GENERATED
          case 'search_queries_generated': {
            const queries = data.queries ?? []

            addMessage(
              'assistant',
              `Generated search queries:\n${queries.join('\n')}`
            )

            addActivity(
              'Search Queries Generated',
              `${queries.length} search queries generated.`
            )

            break
          }

          // SEARCH PROGRESS
          case 'search_progress':
            addMessage('assistant', data.message)

            addActivity(
              'Platform Search',
              data.message,
              'running'
            )
            break

          // PLATFORM RESULTS
          case 'platform_results': {
            const platformSummary = Object.entries(data.platforms ?? {})
              .map(([platform, result]: [string, any]) =>
                `${platform}: ${result.products_found ?? 0} products`
              )
              .join('\n')

            addMessage(
              'assistant',
              `Products found: ${data.products_found ?? 0}\n${platformSummary}`
            )

            addActivity(
              'Products Discovered',
              `${data.products_found ?? 0} products discovered across shopping platforms.`
            )

            break
          }

          // MATCHING STARTED
          case 'matching_started':
            addMessage('assistant', data.message)

            addActivity(
              'Product Matching Started',
              data.message || 'Comparing products against your requirements.',
              'running'
            )
            break

          // SEARCH COMPLETED
          case 'search_completed': {
            const realProducts = data.results?.all_products

            if (
              data.status === 'success' &&
              Array.isArray(realProducts)
            ) {
              setProducts(realProducts)

              console.log(
                'Real products received:',
                realProducts
              )
            } else {
              setProducts([])
            }

            addActivity(
              'Product Matching Completed',
              `${data.total_found ?? 0} products processed. ${data.total_strong_matches ?? 0} strong matches found.`,
              data.status === 'success' ? 'completed' : 'failed'
            )

            addMessage(
              'assistant',
              data.status === 'success'
                ? `Research completed!\n` +
                `Total products: ${data.total_found}\n` +
                `Strong matches: ${data.total_strong_matches}\n` +
                `Alternatives: ${data.total_alternatives}\n` +
                `Unverified: ${data.total_unverified}`
                : 'No products were found. Try changing your requirements.'
            )

            break
          }

          // RECOMMENDATIONS STARTED
          case 'recommendations_started':
            setRecommendations(null)
            setRecommendationsLoading(true)
            setRecommendationsError(null)

            addMessage(
              'assistant',
              data.message ||
              'Our AI is analysing the products to find the best recommendations...'
            )

            addActivity(
              'AI Recommendations Started',
              data.message ||
              'Analysing products to find the best recommendations.',
              'running'
            )

            console.log('AI recommendation process started.')

            break

          // RECOMMENDATIONS COMPLETED
          case 'recommendations_completed': {
            setRecommendationsLoading(false)
            setRecommendations(data.recommendations)
            setHasNewRecommendations(true)

            if (
              data.status === 'success' &&
              data.recommendations &&
              Array.isArray(data.recommendations.items)
            ) {
              setRecommendations(data.recommendations)
              setRecommendationsError(null)

              addActivity(
                'AI Recommendations Completed',
                `${data.recommendations.total ?? data.recommendations.items.length} recommendations generated.`,
                'completed'
              )

              addMessage(
                'assistant',
                `AI recommendation analysis completed!\n${data.recommendations.items.length} products recommended. Visit the Recommendations page to see the results.`
              )

              console.log(
                'AI recommendations received:',
                data.recommendations
              )
            } else {
              setRecommendations(null)

              const errorMessage =
                data.error ||
                'AI recommendation generation failed.'

              setRecommendationsError(errorMessage)

              addActivity(
                'AI Recommendations Failed',
                errorMessage,
                'failed'
              )

              addMessage(
                'assistant',
                'Product research is complete, but AI recommendations could not be generated.'
              )
            }

            break
          }

          // SHOPPING COMPLETED
          case 'shopping_completed':
            addMessage('assistant', data.message)

            addActivity(
              'Shopping Completed',
              data.message || 'Shopping workflow finished.'
            )

            setProcessing(false)
            setAwaitingAnswer(false)
            break

          default:
            console.log('Unhandled backend event:', data)
        }
      }

      ws.onclose = () => {
        setConnected(false)

        setProcessing(false)
        setAwaitingAnswer(false)

        addActivity(
          'Backend Disconnected',
          'Connection to Shopping Buddy backend was lost.',
          'failed'
        )

        if (shouldReconnect) {
          reconnectTimeout = setTimeout(() => {
            console.log('Reconnecting to Shopping Buddy backend...')
            connectWebSocket()
          }, 3000)
        }
      }

      ws.onerror = (error) => {
        console.error('Shopping Buddy WebSocket error:', error)
        setConnected(false)
      }
    }

    connectWebSocket()

    return () => {
      shouldReconnect = false

      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout)
      }

      wsRef.current?.close()
      wsRef.current = null
    }
  }, [])

  // =========================================
  // SEND MESSAGE
  // =========================================

  const handleSend = () => {
    const text = message.trim()
    const ws = wsRef.current

    if (
      !text ||
      !ws ||
      ws.readyState !== WebSocket.OPEN
    ) {
      return
    }

    // ANSWER BACKEND QUESTION
    if (awaitingAnswer) {
      ws.send(
        JSON.stringify({
          type: 'answer',
          message: text,
        })
      )

      addActivity(
        'Requirement Answer Received',
        'Your answer was submitted successfully.'
      )

      setAwaitingAnswer(false)
    }

    // START NEW SHOPPING SESSION
    else {
      if (processing) return

      ws.send(
        JSON.stringify({
          type: 'start_shopping',
          message: text,
        })
      )

      setProducts([])

      setRecommendations(null)
      setRecommendationsLoading(false)
      setRecommendationsError(null)

      addActivity(
        'Shopping Session Started',
        `New shopping request: ${text}`,
        'running'
      )

      setProcessing(true)
    }

    addMessage('user', text)
    setMessage('')
  }

  // =========================================
  // SCREEN NAVIGATION
  // =========================================

  const renderScreen = () => {
    switch (activeScreen) {

      case 'dashboard':
        return (
          <MainWindow
            messages={messages}
            products={products}
            activities={activities}
          />
        )

      case 'search':
        return <SearchPage products={products} />

      case 'comparison':
        return (
          <ComparisonPage
            products={products}
          />
        )

      case 'analysis':
        return <AnalysisPage products={products} />

      case 'recommendations':
        return (
          <RecommendationsPage
            recommendations={recommendations}
            loading={recommendationsLoading}
            error={recommendationsError}
          />
        )

      case 'saved':
        return <SavedPage />

      case 'history':
        return <HistoryPage />

      case 'settings':
        return <SettingsPage />

      default:
        return (
          <MainWindow
            messages={messages}
            products={products}
            activities={activities}
          />
        )
    }
  }

  // =========================================
  // UI
  // =========================================

  return (
    <div className="app-shell">

      {/* TITLEBAR */}
      <header className="titlebar">

        <div className="titlebar-brand">
          <div className="brand-icon">
            <Sparkles size={17} />
          </div>

          <span>Shopping Buddy</span>

          <span className="brand-version">
            DESKTOP
          </span>
        </div>

        <div className="window-controls">

          <button
            className="window-control close"
            onClick={() => window.ipcRenderer.send('window:close')}
            title="Close"
          >
            <X size={10} />
          </button>

          <button
            className="window-control minimize"
            onClick={() => window.ipcRenderer.send('window:minimize')}
            title="Minimize"
          >
            <Minus size={10} />
          </button>

          <button
            className="window-control maximize"
            onClick={() => window.ipcRenderer.send('window:maximize')}
            title="Maximize"
          >
            <Square size={9} />
          </button>

        </div>
      </header>

      {/* NAVIGATION */}
      <SecondaryNav
        activeScreen={activeScreen}
        onNavigate={(screen) => {
          setActiveScreen(screen)

          if (screen === 'recommendations') {
            setHasNewRecommendations(false)
          }
        }}
        hasNewRecommendations={hasNewRecommendations}
      />

      {/* ACTIVE SCREEN */}
      <main className="app-content">
        {renderScreen()}
      </main>

      {/* CHAT INPUT */}
      <footer className="chat-footer">

        <div className="chat-input-wrapper">

          <input
            type="text"
            value={message}
            onChange={event => setMessage(event.target.value)}
            onKeyDown={event => {
              if (event.key === 'Enter') {
                handleSend()
              }
            }}
            placeholder={
              awaitingAnswer
                ? 'Type your answer...'
                : 'Ask Shopping Buddy to find or compare products...'
            }
            disabled={
              !connected ||
              (processing && !awaitingAnswer)
            }
          />

          <button
            className="chat-send-button"
            onClick={handleSend}
            disabled={
              !connected ||
              !message.trim() ||
              (processing && !awaitingAnswer)
            }
            title="Send message"
          >

            {processing && !awaitingAnswer ? (
              <Loader2
                size={16}
                className="spin"
              />
            ) : (
              <Sparkles size={16} />
            )}

          </button>

        </div>

        <span className="chat-footer-hint">

          {!connected
            ? 'Connecting to Shopping Buddy backend...'
            : awaitingAnswer
              ? 'Shopping Buddy is waiting for your answer'
              : processing
                ? 'Shopping Buddy is researching...'
                : 'Connected · Ready to research'}

        </span>

      </footer>

    </div>
  )
}

export default App
