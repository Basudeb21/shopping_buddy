
export interface RecommendedProduct {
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
}

export interface ProductRecommendation {
    product_id: string
    rank: number
    product: RecommendedProduct
    relevance_score: number
    matched_requirements: string[]
    missing_information: string[]
    warnings: string[]
    reason: string
}

export interface RecommendationResult {
    total: number
    items: ProductRecommendation[]
}
