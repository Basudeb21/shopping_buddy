
import { useState } from 'react'
import {
    Bookmark,
    BookmarkX,
    Star,
    Trash2,
    Package,
} from 'lucide-react'

import { mockProducts } from '../data/mockData'
import type { Product } from '../data/mockData'
import './SavedPage.css'

export default function SavedPage() {
    const [savedProducts, setSavedProducts] = useState<Product[]>([
        mockProducts[0],
        mockProducts[2],
    ])

    const removeProduct = (id: number) => {
        setSavedProducts((current) =>
            current.filter((product) => product.id !== id)
        )
    }

    return (
        <div className="page-container saved-page">
            <div className="page-heading">
                <div>
                    <h2>Saved Products</h2>
                    <p>Your personal collection of interesting products</p>
                </div>

                <div className="saved-count">
                    <Bookmark size={13} />
                    {savedProducts.length} SAVED
                </div>
            </div>

            {savedProducts.length > 0 ? (
                <div className="saved-products-grid">
                    {savedProducts.map((product) => (
                        <div className="saved-product-card" key={product.id}>
                            <div className="saved-product-image">
                                <img src={product.image} alt={product.name} />
                                <button
                                    className="saved-remove-button"
                                    onClick={() => removeProduct(product.id)}
                                    title="Remove from saved products"
                                >
                                    <Trash2 size={14} />
                                </button>
                            </div>

                            <div className="saved-product-content">
                                <span className="saved-product-brand">
                                    {product.brand}
                                </span>

                                <h3>{product.name}</h3>

                                <div className="saved-product-rating">
                                    <Star size={12} fill="currentColor" />
                                    {product.rating.toFixed(1)}
                                    <span>({product.reviewCount.toLocaleString('en-IN')} reviews)</span>
                                </div>

                                <div className="saved-product-price">
                                    <strong>
                                        ₹{product.price.toLocaleString('en-IN')}
                                    </strong>
                                    <del>
                                        ₹{product.originalPrice.toLocaleString('en-IN')}
                                    </del>
                                </div>

                                <div className="saved-product-platform">
                                    <Package size={12} />
                                    {product.platform}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                <div className="saved-empty-state">
                    <div className="saved-empty-icon">
                        <BookmarkX size={30} />
                    </div>

                    <h3>No saved products yet</h3>

                    <p>
                        Products you save will appear here so you can easily
                        find and compare them later.
                    </p>
                </div>
            )}
        </div>
    )
}
