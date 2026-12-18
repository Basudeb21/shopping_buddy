
import {
    Brain,
    TrendingDown,
    TrendingUp,
    Star,
    CheckCircle2,
    AlertCircle,
    Sparkles,
} from 'lucide-react'

import './AnalysisPage.css'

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

type AnalysisPageProps = {
    products: BackendProduct[]
}

const formatPrice = (value: number | string | null | undefined) => {
    const price = Number(value)

    if (!Number.isFinite(price)) return 'N/A'

    return `₹${price.toLocaleString('en-IN')}`
}

const formatStatus = (status?: string) => {
    if (!status) return 'Not evaluated'

    return status.replace(/_/g, ' ')
}

export default function AnalysisPage({ products }: AnalysisPageProps) {
    const analyzedProducts = products ?? []

    const recommendedProduct = [...analyzedProducts].sort((a, b) => {
        const scoreA = a.matching?.match_score ?? -1
        const scoreB = b.matching?.match_score ?? -1

        if (scoreA !== scoreB) return scoreB - scoreA

        const ratingA = a.rating ?? -1
        const ratingB = b.rating ?? -1

        if (ratingA !== ratingB) return ratingB - ratingA

        return Number(a.price) - Number(b.price)
    })[0]

    const productsWithPrices = analyzedProducts.filter(
        product => Number.isFinite(Number(product.price))
    )

    const bestPrice = productsWithPrices.length
        ? Math.min(...productsWithPrices.map(product => Number(product.price)))
        : null

    const ratedProducts = analyzedProducts.filter(
        product => product.rating !== null &&
            product.rating !== undefined &&
            Number.isFinite(Number(product.rating))
    )

    const highestRatedProduct = ratedProducts.length
        ? [...ratedProducts].sort(
            (a, b) => Number(b.rating) - Number(a.rating)
        )[0]
        : null

    const hasProducts = analyzedProducts.length > 0

    return (
        <div className="page-container analysis-page">
            <div className="page-heading">
                <div>
                    <h2>AI Product Analysis</h2>
                    <p>Product insights and buying recommendations</p>
                </div>

                <div className="analysis-status">
                    <Sparkles size={13} />
                    LIVE DATA
                </div>
            </div>

            {!hasProducts ? (
                <div className="analysis-empty-state">
                    <Brain size={32} />
                    <h3>No products to analyze</h3>
                    <p>
                        Start a shopping search to receive product recommendations
                        and analysis here.
                    </p>
                </div>
            ) : (
                <>
                    <div className="analysis-overview">
                        <div className="analysis-overview-icon">
                            <Brain size={22} />
                        </div>

                        <div className="analysis-overview-content">
                            <span>TOP RECOMMENDATION</span>
                            <h3>{recommendedProduct.title}</h3>

                            <p>
                                {recommendedProduct.matching?.match_score !== undefined
                                    ? `This product has a ${recommendedProduct.matching.match_score}% matching score based on your shopping requirements.`
                                    : 'This product is currently the leading option based on the available product data.'}
                            </p>
                        </div>

                        <div className="analysis-score">
                            <strong>
                                {recommendedProduct.matching?.match_score !== undefined
                                    ? `${recommendedProduct.matching.match_score}%`
                                    : 'N/A'}
                            </strong>
                            <span>MATCH SCORE</span>
                        </div>
                    </div>

                    <div className="analysis-metrics">
                        <div className="analysis-metric-card">
                            <div className="metric-icon price">
                                <TrendingDown size={17} />
                            </div>
                            <span>BEST PRICE</span>
                            <strong>
                                {bestPrice !== null
                                    ? formatPrice(bestPrice)
                                    : 'N/A'}
                            </strong>
                            <small>Lowest listed price</small>
                        </div>

                        <div className="analysis-metric-card">
                            <div className="metric-icon rating">
                                <Star size={17} />
                            </div>
                            <span>HIGHEST RATING</span>
                            <strong>
                                {highestRatedProduct
                                    ? `${Number(highestRatedProduct.rating).toFixed(1)} / 5`
                                    : 'N/A'}
                            </strong>
                            <small>
                                {highestRatedProduct
                                    ? highestRatedProduct.title
                                    : 'No ratings available'}
                            </small>
                        </div>

                        <div className="analysis-metric-card">
                            <div className="metric-icon value">
                                <TrendingUp size={17} />
                            </div>
                            <span>PRODUCTS ANALYZED</span>
                            <strong>{analyzedProducts.length}</strong>
                            <small>Products from shopping search</small>
                        </div>
                    </div>

                    <div className="analysis-section">
                        <div className="analysis-section-heading">
                            <h3>Product Insights</h3>
                            <span>BASED ON BACKEND DATA</span>
                        </div>

                        <div className="analysis-insights">
                            {analyzedProducts.map((product, index) => {
                                const checks = Object.entries(
                                    product.matching?.checks ?? {}
                                )

                                return (
                                    <div
                                        className="analysis-product-card"
                                        key={product.product_id || `${product.platform}-${index}`}
                                    >
                                        <div className="analysis-product-header">
                                            <div>
                                                <h4>{product.title}</h4>
                                                <span>
                                                    {product.brand || product.platform}
                                                    {product.model ? ` • ${product.model}` : ''}
                                                </span>
                                            </div>

                                            <div className="analysis-product-rating">
                                                <Star size={12} fill="currentColor" />
                                                {product.rating !== null &&
                                                    product.rating !== undefined
                                                    ? Number(product.rating).toFixed(1)
                                                    : 'N/A'}
                                            </div>
                                        </div>

                                        <div className="analysis-product-price">
                                            {formatPrice(product.price)}
                                        </div>

                                        <div className="analysis-product-meta">
                                            <span>
                                                {product.platform}
                                            </span>

                                            <span>
                                                {product.review_count?.toLocaleString('en-IN') ?? 0} reviews
                                            </span>

                                            <span>
                                                Match: {product.matching?.match_score ?? 'N/A'}
                                                {product.matching?.match_score !== undefined ? '%' : ''}
                                            </span>
                                        </div>

                                        <div className="analysis-match-status">
                                            <strong>Matching Status</strong>
                                            <span>
                                                {formatStatus(product.matching?.status)}
                                            </span>
                                        </div>

                                        {checks.length > 0 && (
                                            <div className="analysis-product-points">
                                                <div className="analysis-point-group">
                                                    <strong>
                                                        <CheckCircle2 size={12} />
                                                        Requirement Checks
                                                    </strong>

                                                    {checks.map(([name, check]) => (
                                                        <span key={name}>
                                                            <b>{formatStatus(name)}:</b>{' '}
                                                            {formatStatus(check.status)}
                                                            {check.explanation
                                                                ? ` — ${check.explanation}`
                                                                : ''}
                                                        </span>
                                                    ))}
                                                </div>
                                            </div>
                                        )}

                                        {checks.length === 0 && (
                                            <div className="analysis-no-checks">
                                                <AlertCircle size={13} />
                                                No requirement checks available.
                                            </div>
                                        )}

                                        <a
                                            className="analysis-verdict"
                                            href={product.product_url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                        >
                                            View Product
                                        </a>
                                    </div>
                                )
                            })}
                        </div>
                    </div>

                    <div className="analysis-disclaimer">
                        <AlertCircle size={14} />
                        Recommendations are calculated from the backend matching
                        scores and available product data. Ratings reflect the
                        shopping platform's reported customer ratings.
                    </div>
                </>
            )}
        </div>
    )
}
