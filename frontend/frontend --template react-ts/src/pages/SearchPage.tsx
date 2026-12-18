
import { useMemo, useState } from 'react'
import {
    Search,
    SlidersHorizontal,
    Star,
    ExternalLink,
    PackageSearch,
} from 'lucide-react'

import './SearchPage.css'

type BackendProduct = {
    platform: string
    product_id?: string | null
    title: string
    brand?: string | null
    model?: string | null
    price: number | string
    original_price?: number | string | null
    rating?: number | null
    review_count?: number | null
    product_url: string
    image_url?: string | null
}

type SearchPageProps = {
    products: BackendProduct[]
}

const formatPrice = (price: number | string | null | undefined) => {
    if (price == null || !Number.isFinite(Number(price))) {
        return 'Price unavailable'
    }

    return `₹${Number(price).toLocaleString('en-IN', {
        maximumFractionDigits: 2,
    })}`
}

const formatNumber = (value: number | null | undefined) => {
    if (value == null || !Number.isFinite(Number(value))) {
        return 'N/A'
    }

    return Number(value).toLocaleString('en-IN')
}

const platformName = (platform: string) =>
    platform.charAt(0).toUpperCase() + platform.slice(1).toLowerCase()

export default function SearchPage({ products }: SearchPageProps) {
    const [query, setQuery] = useState('')
    const [platform, setPlatform] = useState('all')

    const platforms = useMemo(
        () => [...new Set(products.map(product => product.platform))],
        [products]
    )

    const filteredProducts = useMemo(() => {
        const normalizedQuery = query.trim().toLowerCase()

        return products.filter(product => {
            const matchesQuery =
                product.title.toLowerCase().includes(normalizedQuery) ||
                (product.brand ?? '').toLowerCase().includes(normalizedQuery) ||
                (product.model ?? '').toLowerCase().includes(normalizedQuery)

            const matchesPlatform =
                platform === 'all' ||
                product.platform.toLowerCase() === platform.toLowerCase()

            return matchesQuery && matchesPlatform
        })
    }, [products, query, platform])

    return (
        <main className="page-container search-page">

            {/* PAGE HEADING */}
            <div className="page-heading">
                <div>
                    <h2>Product Search</h2>
                    <p>Discover products across shopping platforms.</p>
                </div>
            </div>

            {/* SEARCH TOOLBAR */}
            <div className="search-toolbar">

                <div className="search-field">
                    <Search size={17} />

                    <input
                        type="text"
                        placeholder="Search products, brands, models..."
                        value={query}
                        onChange={event => setQuery(event.target.value)}
                    />
                </div>

                <div className="search-filter">
                    <SlidersHorizontal size={15} />

                    <select
                        value={platform}
                        onChange={event => setPlatform(event.target.value)}
                    >
                        <option value="all">All Platforms</option>

                        {platforms.map(item => (
                            <option key={item} value={item}>
                                {platformName(item)}
                            </option>
                        ))}
                    </select>
                </div>

            </div>

            {/* RESULTS HEADER */}
            <div className="search-results-header">
                <h3>Search Results</h3>
                <span>
                    {filteredProducts.length} of {products.length} products
                </span>
            </div>

            {/* PRODUCT GRID */}
            <div className="search-results-grid">

                {filteredProducts.map(product => (
                    <article
                        className="search-product-card"
                        key={`${product.platform}-${product.product_id ?? product.product_url}`}
                    >

                        <div className="search-product-image">
                            {product.image_url ? (
                                <img
                                    src={product.image_url}
                                    alt={product.title}
                                    loading="lazy"
                                />
                            ) : (
                                <PackageSearch size={30} />
                            )}
                        </div>

                        <div className="search-product-content">

                            <span className="product-brand">
                                {product.brand || 'Unknown brand'}
                            </span>

                            <h3>{product.title}</h3>

                            {product.model && (
                                <span className="search-product-model">
                                    Model: {product.model}
                                </span>
                            )}

                            <div className="search-product-rating">

                                <Star size={13} fill="currentColor" />

                                <span>
                                    {product.rating != null &&
                                        Number.isFinite(Number(product.rating))
                                        ? Number(product.rating).toFixed(1)
                                        : 'No rating'}
                                </span>

                                <span>
                                    ({formatNumber(product.review_count)})
                                </span>

                            </div>

                            <div className="search-product-price">

                                <strong>
                                    {formatPrice(product.price)}
                                </strong>

                                {product.original_price != null &&
                                    Number(product.original_price) > Number(product.price) && (
                                        <del>
                                            {formatPrice(product.original_price)}
                                        </del>
                                    )}

                            </div>

                            <div className="search-product-footer">

                                <span className="search-product-platform">
                                    {platformName(product.platform)}
                                </span>

                                <a
                                    href={product.product_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    title="View product"
                                >
                                    <ExternalLink size={14} />
                                </a>

                            </div>

                        </div>
                    </article>
                ))}

                {filteredProducts.length === 0 && (
                    <div className="search-empty-state">
                        <Search size={28} />

                        <h3>
                            {products.length === 0
                                ? 'No products available'
                                : 'No products found'}
                        </h3>

                        <p>
                            {products.length === 0
                                ? 'Start a shopping search to discover products here.'
                                : 'Try another product name, brand or platform.'}
                        </p>
                    </div>
                )}

            </div>

        </main>
    )
}
