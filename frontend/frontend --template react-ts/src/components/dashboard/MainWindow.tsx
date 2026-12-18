
import { useEffect, useRef, useState } from 'react'

import {
    Activity,
    CheckCircle2,
    Clock3,
    MessageSquare,
    Package,
    Search,
    Star,
    TrendingDown,
    ExternalLink,
    AlertCircle,
    HelpCircle
} from 'lucide-react'

import './MainWindow.css'

// =========================================
// TYPES
// =========================================

export type ConversationMessage = {
    id: number
    sender: 'user' | 'assistant'
    message: string
    time: string
}

export type SystemActivity = {
    id: number
    title: string
    description: string
    status: 'completed' | 'running' | 'failed'
    time: string
}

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

type MainWindowProps = {
    messages: ConversationMessage[]
    products: BackendProduct[]
    activities: SystemActivity[]
}

// =========================================
// COMPONENT
// =========================================

export default function MainWindow({
    messages,
    products,
    activities
}: MainWindowProps) {

    const [selectedProductId, setSelectedProductId] = useState<string | null>(null)
    const [activePlatform, setActivePlatform] = useState('All')

    const conversationEndRef = useRef<HTMLDivElement>(null)

    // =========================================
    // AUTO SCROLL CONVERSATION
    // =========================================

    useEffect(() => {
        conversationEndRef.current?.scrollIntoView({
            behavior: 'smooth',
            block: 'end'
        })
    }, [messages])

    // =========================================
    // PRODUCT SELECTION
    // =========================================

    const getProductId = (product: BackendProduct, index: number) =>
        product.product_id
            ? `${product.platform}-${product.product_id}`
            : `${product.platform}-${product.title}-${index}`

    useEffect(() => {
        setSelectedProductId(
            products.length > 0
                ? getProductId(products[0], 0)
                : null
        )
    }, [products])

    const selectedProduct = products.find(
        (product, index) =>
            getProductId(product, index) === selectedProductId
    ) ?? products[0]

    // =========================================
    // PLATFORM FILTER
    // =========================================

    const platforms = [
        'All',
        ...Array.from(
            new Set(products.map(product => product.platform))
        )
    ]

    const filteredProducts = activePlatform === 'All'
        ? products
        : products.filter(
            product =>
                product.platform.toLowerCase() === activePlatform.toLowerCase()
        )

    // =========================================
    // FORMAT HELPERS
    // =========================================

    const formatPrice = (price?: number | string | null) => {
        if (price === null || price === undefined || price === '') {
            return 'Not available'
        }

        const numericPrice = Number(price)

        if (!Number.isFinite(numericPrice)) {
            return 'Not available'
        }

        return `₹${numericPrice.toLocaleString('en-IN')}`
    }

    const formatStatus = (status?: string) => {
        if (!status) return 'Unknown'

        return status.replace(/_/g, ' ')
    }

    const getStatusIcon = (status?: string) => {
        switch (status) {
            case 'matched':
                return <CheckCircle2 size={13} />

            case 'not_matched':
                return <AlertCircle size={13} />

            default:
                return <HelpCircle size={13} />
        }
    }

    const getStatusClass = (status?: string) => {
        switch (status) {
            case 'matched':
                return 'matched'

            case 'not_matched':
                return 'not-matched'

            case 'related':
                return 'related'

            case 'different_variant':
                return 'different-variant'

            default:
                return 'unknown'
        }
    }

    const renderRequirementValue = (value: unknown) => {
        if (value === null || value === undefined) {
            return 'Not available'
        }

        if (typeof value === 'object') {
            return JSON.stringify(value)
        }

        return String(value)
    }

    // =========================================
    // RENDER
    // =========================================

    return (
        <main className="workspace">

            {/* ================================= */}
            {/* LEFT COLUMN */}
            {/* ================================= */}

            <div className="left-column">

                {/* AI CONVERSATION */}

                <section className="panel conversation-panel">

                    <div className="panel-header">
                        <div className="panel-title">
                            <MessageSquare size={16} />
                            <h3>AI Conversation</h3>
                        </div>

                        <span className="live-indicator">
                            LIVE
                        </span>
                    </div>

                    <div className="panel-body conversation-body">

                        {messages.length === 0 ? (
                            <div className="conversation-empty">
                                <MessageSquare size={24} />

                                <p>Your conversation will appear here.</p>

                                <span>
                                    Ask Shopping Buddy to find a product.
                                </span>
                            </div>
                        ) : (
                            messages.map(message => (
                                <div
                                    key={message.id}
                                    className={`message ${message.sender === 'user'
                                        ? 'user-message'
                                        : 'assistant-message'
                                        }`}
                                >
                                    <div className="message-content">

                                        <span className="message-sender">
                                            {message.sender === 'user'
                                                ? 'You'
                                                : 'Shopping Buddy'}
                                        </span>

                                        <p>{message.message}</p>

                                        <span className="message-time">
                                            {message.time}
                                        </span>

                                    </div>
                                </div>
                            ))
                        )}

                        <div ref={conversationEndRef} />

                    </div>
                </section>

                {/* SYSTEM ACTIVITY */}

                <section className="panel activity-panel">

                    <div className="panel-header">

                        <div className="panel-title">
                            <Activity size={16} />
                            <h3>System Activity</h3>
                        </div>

                        <span className="activity-count">
                            {activities.length.toString().padStart(2, '0')} EVENTS
                        </span>

                    </div>

                    <div className="panel-body activity-body">

                        {activities.length === 0 ? (
                            <div className="conversation-empty">
                                <Activity size={24} />

                                <p>No system activity yet.</p>

                                <span>
                                    Shopping workflow events will appear here.
                                </span>
                            </div>
                        ) : (
                            activities.map(activity => (
                                <div
                                    className="activity-item"
                                    key={activity.id}
                                >

                                    <div className={`activity-icon ${activity.status}`}>

                                        {activity.status === 'completed' ? (
                                            <CheckCircle2 size={14} />
                                        ) : activity.status === 'failed' ? (
                                            <AlertCircle size={14} />
                                        ) : (
                                            <Clock3 size={14} />
                                        )}

                                    </div>

                                    <div className="activity-info">

                                        <strong>
                                            {activity.title}
                                        </strong>

                                        <p>
                                            {activity.description}
                                        </p>

                                    </div>

                                    <span className="activity-time">
                                        {activity.time}
                                    </span>

                                </div>
                            ))
                        )}

                    </div>
                </section>

            </div>

            {/* ================================= */}
            {/* CENTER COLUMN */}
            {/* ================================= */}

            <div className="center-column">

                <section className="panel discovery-panel">

                    <div className="panel-header">

                        <div className="panel-title">
                            <Search size={16} />
                            <h3>Product Discovery</h3>
                        </div>

                        <span className="result-count">
                            {filteredProducts.length} PRODUCTS
                        </span>

                    </div>

                    {/* PLATFORM FILTER */}

                    <div className="platform-tabs">

                        {platforms.map(platform => (
                            <button
                                key={platform}
                                className={
                                    activePlatform === platform
                                        ? 'active'
                                        : ''
                                }
                                onClick={() => setActivePlatform(platform)}
                            >
                                {platform}
                            </button>
                        ))}

                    </div>

                    {/* PRODUCT LIST */}

                    <div className="product-list">

                        {filteredProducts.length === 0 ? (

                            <div className="conversation-empty">
                                <Package size={28} />

                                <p>No products found.</p>

                                <span>
                                    Start a shopping search to discover products.
                                </span>
                            </div>

                        ) : (

                            filteredProducts.map(product => {

                                const originalIndex = products.indexOf(product)

                                const productId = getProductId(
                                    product,
                                    originalIndex
                                )

                                return (
                                    <article
                                        key={productId}
                                        className={`product-card ${selectedProductId === productId
                                            ? 'selected'
                                            : ''
                                            }`}
                                        onClick={() => setSelectedProductId(productId)}
                                    >

                                        <div className="product-image">

                                            {product.image_url ? (
                                                <img
                                                    src={product.image_url}
                                                    alt={product.title}
                                                />
                                            ) : (
                                                <Package size={28} />
                                            )}

                                        </div>

                                        <div className="product-info">

                                            <span className="product-brand">
                                                {product.brand || product.platform}
                                            </span>

                                            <h4>{product.title}</h4>

                                            <div className="product-rating">

                                                {product.rating !== null &&
                                                    product.rating !== undefined ? (
                                                    <>
                                                        <Star
                                                            size={13}
                                                            fill="currentColor"
                                                        />

                                                        <span>
                                                            {product.rating}
                                                        </span>
                                                    </>
                                                ) : (
                                                    <span>No rating</span>
                                                )}

                                                <span className="review-count">
                                                    ({(
                                                        product.review_count ?? 0
                                                    ).toLocaleString('en-IN')} reviews)
                                                </span>

                                            </div>

                                            <div className="product-price">

                                                <strong>
                                                    {formatPrice(product.price)}
                                                </strong>

                                                {product.original_price != null && (
                                                    <del>
                                                        {formatPrice(product.original_price)}
                                                    </del>
                                                )}

                                            </div>

                                            <span className="product-platform">
                                                {product.platform}
                                            </span>

                                            {product.matching && (
                                                <span className="product-platform">
                                                    Match: {product.matching.match_score ?? 0}%
                                                </span>
                                            )}

                                        </div>

                                        <div className="product-select-indicator">
                                            {selectedProductId === productId
                                                ? 'SELECTED'
                                                : 'VIEW'}
                                        </div>

                                    </article>
                                )
                            })

                        )}

                    </div>

                </section>

            </div>

            {/* ================================= */}
            {/* RIGHT COLUMN */}
            {/* ================================= */}

            <div className="right-column">

                {/* PRODUCT INSPECTOR */}

                <section className="panel inspector-panel">

                    <div className="panel-header">

                        <div className="panel-title">
                            <Package size={16} />
                            <h3>Product Inspector</h3>
                        </div>

                    </div>

                    <div className="panel-body inspector-body">

                        {!selectedProduct ? (

                            <div className="conversation-empty">
                                <Package size={28} />

                                <p>No product selected.</p>

                                <span>
                                    Your discovered products will appear here.
                                </span>
                            </div>

                        ) : (

                            <>

                                <div className="inspector-image">

                                    {selectedProduct.image_url ? (
                                        <img
                                            src={selectedProduct.image_url}
                                            alt={selectedProduct.title}
                                        />
                                    ) : (
                                        <Package size={40} />
                                    )}

                                </div>

                                <span className="product-brand">
                                    {selectedProduct.brand || 'Brand not available'}
                                </span>

                                <h3>{selectedProduct.title}</h3>

                                <div className="inspector-rating">

                                    {selectedProduct.rating !== null &&
                                        selectedProduct.rating !== undefined ? (
                                        <>
                                            <Star size={14} fill="currentColor" />

                                            <strong>
                                                {selectedProduct.rating}
                                            </strong>
                                        </>
                                    ) : (
                                        <strong>No rating</strong>
                                    )}

                                    <span>
                                        {(
                                            selectedProduct.review_count ?? 0
                                        ).toLocaleString('en-IN')} reviews
                                    </span>

                                </div>

                                <div className="inspector-price">

                                    <strong>
                                        {formatPrice(selectedProduct.price)}
                                    </strong>

                                    {selectedProduct.original_price != null && (
                                        <del>
                                            {formatPrice(selectedProduct.original_price)}
                                        </del>
                                    )}

                                </div>

                                <p className="inspector-description">
                                    {selectedProduct.description ||
                                        'No product description available.'}
                                </p>

                                {/* PRODUCT DETAILS */}

                                <div className="inspector-section">

                                    <h4>PRODUCT DETAILS</h4>

                                    <div className="feature-item">
                                        <span>
                                            Platform: {selectedProduct.platform}
                                        </span>
                                    </div>

                                    <div className="feature-item">
                                        <span>
                                            Seller: {selectedProduct.seller || 'Not available'}
                                        </span>
                                    </div>

                                    <div className="feature-item">
                                        <span>
                                            Availability: {selectedProduct.availability || 'Unknown'}
                                        </span>
                                    </div>

                                    <div className="feature-item">
                                        <span>
                                            Delivery: {formatPrice(selectedProduct.delivery_charge)}
                                        </span>
                                    </div>

                                    {selectedProduct.model && (
                                        <div className="feature-item">
                                            <span>
                                                Model: {selectedProduct.model}
                                            </span>
                                        </div>
                                    )}

                                </div>

                                {/* MATCHING SUMMARY */}

                                <div className="inspector-section">

                                    <h4>AI MATCH ANALYSIS</h4>

                                    {selectedProduct.matching ? (
                                        <>

                                            <div className="feature-item">
                                                <CheckCircle2 size={13} />

                                                <span>
                                                    Match score: {selectedProduct.matching.match_score ?? 0}%
                                                </span>
                                            </div>

                                            <div className="feature-item">
                                                <CheckCircle2 size={13} />

                                                <span>
                                                    Confidence: {selectedProduct.matching.confidence ?? 0}%
                                                </span>
                                            </div>

                                            <div className="feature-item">
                                                <span>
                                                    Classification: {formatStatus(selectedProduct.matching.status)}
                                                </span>
                                            </div>

                                        </>
                                    ) : (
                                        <p>Matching information unavailable.</p>
                                    )}

                                </div>

                                {selectedProduct.product_url && (
                                    <a
                                        href={selectedProduct.product_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="product-platform"
                                    >
                                        View original listing
                                        <ExternalLink size={13} />
                                    </a>
                                )}

                            </>

                        )}

                    </div>

                </section>

                {/* COMPARISON & REVIEWS */}

                <section className="panel comparison-panel">

                    <div className="panel-header">

                        <div className="panel-title">
                            <TrendingDown size={16} />
                            <h3>Comparison & Reviews</h3>
                        </div>

                    </div>

                    <div className="panel-body comparison-body">

                        {!selectedProduct ? (

                            <p>Product comparison will appear here.</p>

                        ) : (

                            <>

                                <div className="verdict-section">

                                    <span className="section-label">
                                        MATCHING SUMMARY
                                    </span>

                                    <p>
                                        {selectedProduct.matching
                                            ? `This product is classified as ${formatStatus(selectedProduct.matching.status)} with a match score of ${selectedProduct.matching.match_score ?? 0}% and confidence of ${selectedProduct.matching.confidence ?? 0}%.`
                                            : 'No matching analysis is available for this product.'}
                                    </p>

                                </div>

                                <div className="inspector-section">

                                    <h4>REQUIREMENT CHECKS</h4>

                                    {selectedProduct.matching?.checks &&
                                        Object.keys(selectedProduct.matching.checks).length > 0 ? (

                                        Object.entries(
                                            selectedProduct.matching.checks
                                        ).map(([field, check]) => (

                                            <div
                                                className={`feature-item ${getStatusClass(check.status)}`}
                                                key={field}
                                            >

                                                {getStatusIcon(check.status)}

                                                <div>

                                                    <strong>
                                                        {formatStatus(field)}
                                                    </strong>

                                                    <p>
                                                        Status: {formatStatus(check.status)}
                                                    </p>

                                                    <p>
                                                        Requested: {renderRequirementValue(check.requested)}
                                                    </p>

                                                    <p>
                                                        Actual: {renderRequirementValue(check.actual)}
                                                    </p>

                                                    {check.explanation && (
                                                        <p>{check.explanation}</p>
                                                    )}

                                                </div>

                                            </div>

                                        ))

                                    ) : (
                                        <p>No requirement checks available.</p>
                                    )}

                                </div>

                                <div className="comparison-prices">

                                    <span className="section-label">
                                        PRICE COMPARISON
                                    </span>

                                    {products.map((product, index) => (

                                        <div
                                            className="comparison-price-row"
                                            key={getProductId(product, index)}
                                        >

                                            <span>
                                                {product.brand || product.platform}
                                                {' · '}
                                                {product.platform}
                                            </span>

                                            <strong>
                                                {formatPrice(product.price)}
                                            </strong>

                                        </div>

                                    ))}

                                </div>

                            </>

                        )}

                    </div>

                </section>

            </div>

        </main>
    )
}
