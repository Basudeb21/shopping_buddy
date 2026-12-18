
import { Sparkles, Loader2 } from 'lucide-react'
import type { RecommendationResult } from '../types/recommendation'

interface RecommendationsPageProps {
    recommendations: RecommendationResult | null
    loading: boolean
    error: string | null
}

function RecommendationsPage({
    recommendations,
    loading,
    error,
}: RecommendationsPageProps) {
    const containerStyle: React.CSSProperties = {
        padding: '28px',
        height: '100%',
        overflowY: 'auto',
        color: 'var(--text-primary, #ffffff)',
    }

    if (loading) {
        return (
            <div style={containerStyle}>
                <h2>AI Recommendations</h2>
                <div style={{ textAlign: 'center', padding: '50px 20px' }}>
                    <Loader2 size={32} className="spin" />
                    <h3>Analysing Products</h3>
                    <p>AI is comparing products and selecting the best options.</p>
                </div>
            </div>
        )
    }

    if (error) {
        return (
            <div style={containerStyle}>
                <h2>AI Recommendations</h2>
                <div
                    style={{
                        padding: '24px',
                        borderRadius: '12px',
                        background: 'rgba(239,68,68,0.08)',
                    }}
                >
                    <h3>Recommendation Failed</h3>
                    <p>{error}</p>
                </div>
            </div>
        )
    }

    if (!recommendations || recommendations.items.length === 0) {
        return (
            <div style={containerStyle}>
                <h2>AI Recommendations</h2>
                <div style={{ textAlign: 'center', padding: '50px 20px' }}>
                    <Sparkles size={32} color="#a78bfa" />
                    <h3>No Recommendations Yet</h3>
                    <p>Start a product search to receive AI-powered recommendations.</p>
                </div>
            </div>
        )
    }

    return (
        <div style={containerStyle}>
            <div style={{ marginBottom: '28px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <Sparkles size={22} color="#a78bfa" />
                    <h2 style={{ margin: 0, fontSize: '24px' }}>
                        AI Recommendations
                    </h2>
                </div>

                <p style={{ opacity: 0.65, fontSize: '14px' }}>
                    Products selected and ranked by Shopping Buddy AI.
                </p>
            </div>

            <div
                style={{
                    marginBottom: '20px',
                    padding: '16px 20px',
                    borderRadius: '12px',
                    background: 'rgba(167,139,250,0.09)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                }}
            >
                <div>
                    <strong style={{ fontSize: '20px' }}>
                        {recommendations.total} Best Products
                    </strong>
                    <p style={{ margin: '5px 0 0', fontSize: '13px', opacity: 0.65 }}>
                        Selected by AI from your search results.
                    </p>
                </div>
                <Sparkles size={24} color="#a78bfa" />
            </div>

            <div
                style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                    gap: '18px',
                }}
            >
                {recommendations.items.map((item) => {
                    const product = item.product
                    const score = Math.max(0, Math.min(100, item.relevance_score))
                    const currency = product.currency === 'INR'
                        ? '₹'
                        : `${product.currency ?? ''} `

                    return (
                        <article
                            key={`${item.product_id}-${item.rank}`}
                            style={{
                                padding: '20px',
                                borderRadius: '14px',
                                background: 'rgba(255,255,255,0.045)',
                                border: '1px solid rgba(255,255,255,0.09)',
                                display: 'flex',
                                flexDirection: 'column',
                                gap: '15px',
                            }}
                        >
                            {/* RANK */}
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span style={{ color: '#c4b5fd', fontSize: '13px' }}>
                                    #{item.rank} Recommendation
                                </span>
                                <strong style={{ color: '#a78bfa' }}>
                                    {score}/100
                                </strong>
                            </div>

                            {/* IMAGE */}
                            {product.image_url && (
                                <div
                                    style={{
                                        height: '180px',
                                        display: 'flex',
                                        justifyContent: 'center',
                                        alignItems: 'center',
                                        background: '#ffffff',
                                        borderRadius: '10px',
                                        overflow: 'hidden',
                                    }}
                                >
                                    <img
                                        src={product.image_url}
                                        alt={product.title}
                                        style={{
                                            maxWidth: '100%',
                                            maxHeight: '100%',
                                            objectFit: 'contain',
                                        }}
                                    />
                                </div>
                            )}

                            {/* PRODUCT DETAILS */}
                            <div>
                                <small style={{ opacity: 0.6 }}>
                                    {product.platform}
                                    {product.brand ? ` · ${product.brand}` : ''}
                                </small>

                                <h3 style={{ fontSize: '16px', lineHeight: 1.5 }}>
                                    {product.title}
                                </h3>

                                <strong style={{ fontSize: '21px' }}>
                                    {currency}
                                    {Number(product.price).toLocaleString('en-IN')}
                                </strong>

                                {product.original_price &&
                                    Number(product.original_price) > Number(product.price) && (
                                        <span
                                            style={{
                                                marginLeft: '10px',
                                                textDecoration: 'line-through',
                                                opacity: 0.5,
                                                fontSize: '13px',
                                            }}
                                        >
                                            {currency}
                                            {Number(product.original_price).toLocaleString('en-IN')}
                                        </span>
                                    )}

                                {product.rating != null && (
                                    <p style={{ fontSize: '13px', opacity: 0.7 }}>
                                        ★ {product.rating}/5
                                        {product.review_count != null &&
                                            ` · ${product.review_count.toLocaleString('en-IN')} reviews`}
                                    </p>
                                )}
                            </div>

                            {/* RELEVANCE */}
                            <div>
                                <div
                                    style={{
                                        display: 'flex',
                                        justifyContent: 'space-between',
                                        fontSize: '12px',
                                        marginBottom: '7px',
                                    }}
                                >
                                    <span>AI Relevance</span>
                                    <strong>{score}%</strong>
                                </div>

                                <div
                                    style={{
                                        height: '6px',
                                        borderRadius: '10px',
                                        background: 'rgba(255,255,255,0.1)',
                                        overflow: 'hidden',
                                    }}
                                >
                                    <div
                                        style={{
                                            width: `${score}%`,
                                            height: '100%',
                                            background: '#a78bfa',
                                        }}
                                    />
                                </div>
                            </div>

                            {/* AI REASON */}
                            <div
                                style={{
                                    padding: '14px',
                                    borderRadius: '10px',
                                    background: 'rgba(167,139,250,0.08)',
                                }}
                            >
                                <strong
                                    style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: '7px',
                                        color: '#c4b5fd',
                                        fontSize: '13px',
                                    }}
                                >
                                    <Sparkles size={15} />
                                    Why AI recommends this
                                </strong>

                                <p style={{ fontSize: '13px', lineHeight: 1.7 }}>
                                    {item.reason}
                                </p>
                            </div>

                            {/* MATCHED REQUIREMENTS */}
                            {item.matched_requirements.length > 0 && (
                                <div>
                                    <strong style={{ fontSize: '13px', color: '#34d399' }}>
                                        ✓ Matched Requirements
                                    </strong>

                                    <ul style={{ fontSize: '12px', lineHeight: 1.8 }}>
                                        {item.matched_requirements.map((requirement, index) => (
                                            <li key={index}>{requirement}</li>
                                        ))}
                                    </ul>
                                </div>
                            )}

                            {/* MISSING INFORMATION */}
                            {item.missing_information.length > 0 && (
                                <div>
                                    <strong style={{ fontSize: '13px', color: '#fbbf24' }}>
                                        Missing Information
                                    </strong>

                                    <ul style={{ fontSize: '12px', lineHeight: 1.8 }}>
                                        {item.missing_information.map((info, index) => (
                                            <li key={index}>{info}</li>
                                        ))}
                                    </ul>
                                </div>
                            )}

                            {/* WARNINGS */}
                            {item.warnings.length > 0 && (
                                <div
                                    style={{
                                        padding: '12px',
                                        borderRadius: '8px',
                                        background: 'rgba(245,158,11,0.08)',
                                    }}
                                >
                                    <strong style={{ fontSize: '12px', color: '#fbbf24' }}>
                                        Warnings
                                    </strong>

                                    {item.warnings.map((warning, index) => (
                                        <p key={index} style={{ fontSize: '12px' }}>
                                            {warning}
                                        </p>
                                    ))}
                                </div>
                            )}

                            {/* PRODUCT LINK */}
                            {product.product_url && (
                                <a
                                    href={product.product_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                        marginTop: 'auto',
                                        padding: '12px',
                                        borderRadius: '9px',
                                        background: '#7c3aed',
                                        color: '#ffffff',
                                        textAlign: 'center',
                                        textDecoration: 'none',
                                        fontSize: '13px',
                                        fontWeight: 700,
                                    }}
                                >
                                    View Product ↗
                                </a>
                            )}
                        </article>
                    )
                })}
            </div>
        </div>
    )
}

export default RecommendationsPage
