
import { useMemo, useState } from 'react'
import {
    ExternalLink,
    GitCompareArrows,
    Star,
    ArrowUpDown,
    PackageSearch,
    SlidersHorizontal,
} from 'lucide-react'
import './ComparisonPage.css'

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
        checks?: Record<string, {
            status: string
            requested?: unknown
            actual?: unknown
            explanation?: string
        }>
    }
}

type SortOption =
    | 'price_low'
    | 'price_high'
    | 'rating_high'
    | 'rating_low'
    | 'reviews'

type ComparisonPageProps = {
    products: BackendProduct[]
}

const formatPrice = (
    price: number | string | null | undefined
) => {
    const value = Number(price)

    if (!Number.isFinite(value)) return 'Price unavailable'

    return `₹${value.toLocaleString('en-IN', {
        maximumFractionDigits: 2,
    })}`
}

const formatNumber = (value: number | null | undefined) => {
    if (value == null || !Number.isFinite(Number(value))) return 'N/A'

    return Number(value).toLocaleString('en-IN')
}

const platformName = (platform: string) =>
    platform.charAt(0).toUpperCase() + platform.slice(1).toLowerCase()

export default function ComparisonPage({
    products,
}: ComparisonPageProps) {
    const [sortBy, setSortBy] = useState<SortOption>('price_low')
    const [selectedPlatform, setSelectedPlatform] = useState('all')

    const platforms = useMemo(
        () => [...new Set(products.map(product => product.platform))],
        [products]
    )

    const sortedProducts = useMemo(() => {
        const filtered = products.filter(product =>
            selectedPlatform === 'all' ||
            product.platform.toLowerCase() === selectedPlatform.toLowerCase()
        )

        return [...filtered].sort((a, b) => {
            const priceA = Number(a.price)
            const priceB = Number(b.price)

            const ratingA = a.rating == null ? null : Number(a.rating)
            const ratingB = b.rating == null ? null : Number(b.rating)

            const reviewsA = a.review_count ?? -1
            const reviewsB = b.review_count ?? -1

            switch (sortBy) {
                case 'price_low':
                    return priceA - priceB

                case 'price_high':
                    return priceB - priceA

                case 'rating_high':
                    if (ratingA == null) return 1
                    if (ratingB == null) return -1
                    return ratingB - ratingA

                case 'rating_low':
                    if (ratingA == null) return 1
                    if (ratingB == null) return -1
                    return ratingA - ratingB

                case 'reviews':
                    return reviewsB - reviewsA

                default:
                    return 0
            }
        })
    }, [products, sortBy, selectedPlatform])

    return (
        <main className="page-container comparison-page">

            {/* PAGE HEADING */}
            <div className="page-heading">
                <div>
                    <h2>Product Comparison</h2>
                    <p>
                        Compare prices, ratings and product matches across platforms.
                    </p>
                </div>

                <span className="comparison-total">
                    <GitCompareArrows size={14} />
                    {sortedProducts.length} PRODUCTS
                </span>
            </div>

            {/* FILTER TOOLBAR */}
            <div className="comparison-toolbar">

                <div className="comparison-filter">
                    <SlidersHorizontal size={15} />

                    <select
                        value={selectedPlatform}
                        onChange={event => setSelectedPlatform(event.target.value)}
                    >
                        <option value="all">All Platforms</option>

                        {platforms.map(platform => (
                            <option key={platform} value={platform}>
                                {platformName(platform)}
                            </option>
                        ))}
                    </select>
                </div>

                <div className="comparison-filter">
                    <ArrowUpDown size={15} />

                    <select
                        value={sortBy}
                        onChange={event =>
                            setSortBy(event.target.value as SortOption)
                        }
                    >
                        <option value="price_low">Price: Low to High</option>
                        <option value="price_high">Price: High to Low</option>
                        <option value="rating_high">Rating: High to Low</option>
                        <option value="rating_low">Rating: Low to High</option>
                        <option value="reviews">Most Reviewed</option>
                    </select>
                </div>

            </div>

            {/* PRODUCT LIST */}
            <div className="comparison-products">

                {sortedProducts.length === 0 ? (

                    <div className="comparison-empty">
                        <PackageSearch size={38} />

                        <h3>No products available</h3>

                        <p>
                            Start a shopping search to discover products here.
                        </p>
                    </div>

                ) : (

                    sortedProducts.map((product) => (
                        <article
                            className="comparison-product-card"
                            key={`${product.platform}-${product.product_id ?? product.product_url}`}
                        >

                            {/* PRODUCT IMAGE */}
                            <div className="comparison-image">
                                {product.image_url ? (
                                    <img
                                        src={product.image_url}
                                        alt={product.title}
                                        loading="lazy"
                                    />
                                ) : (
                                    <PackageSearch size={32} />
                                )}
                            </div>

                            {/* PRODUCT DETAILS */}
                            <div className="comparison-details">

                                <div className="comparison-product-meta">
                                    <span className="comparison-platform">
                                        {platformName(product.platform)}
                                    </span>

                                    {product.matching?.match_score != null && (
                                        <span className="comparison-match">
                                            {Math.round(product.matching.match_score)}% Match
                                        </span>
                                    )}
                                </div>

                                <h3>{product.title}</h3>

                                <p className="comparison-brand">
                                    {product.brand || 'Brand unavailable'}
                                    {product.model ? ` · ${product.model}` : ''}
                                </p>

                                <div className="comparison-product-stats">

                                    <span className="comparison-rating">
                                        <Star size={13} fill="currentColor" />
                                        {product.rating != null
                                            ? `${product.rating.toFixed(1)} / 5`
                                            : 'No rating'}
                                    </span>

                                    <span>
                                        {formatNumber(product.review_count)} reviews
                                    </span>

                                    {product.availability && (
                                        <span>{product.availability}</span>
                                    )}

                                </div>

                                {product.seller && (
                                    <p className="comparison-seller">
                                        Seller: {product.seller}
                                    </p>
                                )}

                            </div>

                            {/* PRICE & ACTION */}
                            <div className="comparison-price-section">

                                <strong className="comparison-card-price">
                                    {formatPrice(product.price)}
                                </strong>

                                {product.original_price != null &&
                                    Number(product.original_price) > Number(product.price) && (
                                        <del>
                                            {formatPrice(product.original_price)}
                                        </del>
                                    )}

                                {product.delivery_charge != null && (
                                    <span className="comparison-delivery">
                                        Delivery: {formatPrice(product.delivery_charge)}
                                    </span>
                                )}

                                <a
                                    className="comparison-buy-button"
                                    href={product.product_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                >
                                    View Product
                                    <ExternalLink size={13} />
                                </a>

                            </div>

                        </article>
                    ))

                )}

            </div>

        </main>
    )
}
