
export interface Product {
    id: number
    name: string
    brand: string
    price: number
    originalPrice: number
    rating: number
    reviewCount: number
    platform: string
    image: string
    description: string
    features: string[]
    pros: string[]
    cons: string[]
    verdict: string
}

export const mockProducts: Product[] = [
    {
        id: 1,
        name: 'Sony WH-CH520',
        brand: 'Sony',
        price: 4490,
        originalPrice: 5990,
        rating: 4.4,
        reviewCount: 12450,
        platform: 'Amazon',
        image: 'https://placehold.co/400x300/172333/36c5e8?text=Sony+WH-CH520',
        description: 'Wireless Bluetooth headphones with long battery life and a lightweight design.',
        features: ['50-hour battery life', 'Bluetooth 5.2', 'Multipoint connection', '30mm drivers'],
        pros: ['Excellent battery life', 'Lightweight', 'Good sound quality'],
        cons: ['No active noise cancellation', 'No 3.5mm audio jack'],
        verdict: 'A great everyday wireless headphone with excellent battery life.'
    },
    {
        id: 2,
        name: 'JBL Tune 770NC',
        brand: 'JBL',
        price: 4999,
        originalPrice: 7999,
        rating: 4.3,
        reviewCount: 8320,
        platform: 'Flipkart',
        image: 'https://placehold.co/400x300/172333/9b8afb?text=JBL+Tune+770NC',
        description: 'Wireless headphones with adaptive noise cancellation and JBL Pure Bass.',
        features: ['Adaptive noise cancellation', '70-hour battery life', 'Bluetooth 5.3', 'Fast charging'],
        pros: ['Active noise cancellation', 'Powerful bass', 'Long battery life'],
        cons: ['Bass may be too strong', 'Plastic build quality'],
        verdict: 'A strong choice if noise cancellation and bass are priorities.'
    },
    {
        id: 3,
        name: 'boAt Rockerz 551ANC',
        brand: 'boAt',
        price: 2999,
        originalPrice: 4999,
        rating: 4.1,
        reviewCount: 5680,
        platform: 'Amazon',
        image: 'https://placehold.co/400x300/172333/35c98a?text=boAt+Rockerz',
        description: 'Budget-friendly wireless headphones with active noise cancellation.',
        features: ['Active noise cancellation', '100-hour playback', 'Bluetooth', 'ASAP Charge'],
        pros: ['Affordable', 'Long advertised battery life', 'Good bass'],
        cons: ['Average microphone', 'Bass-heavy sound'],
        verdict: 'A budget-oriented option for casual listening.'
    },
    {
        id: 4,
        name: 'Soundcore Q20i',
        brand: 'Soundcore',
        price: 3999,
        originalPrice: 5999,
        rating: 4.5,
        reviewCount: 6740,
        platform: 'Amazon',
        image: 'https://placehold.co/400x300/172333/ffbd2e?text=Soundcore+Q20i',
        description: 'Hybrid noise cancelling headphones with customizable EQ.',
        features: ['Hybrid noise cancellation', '40-hour battery with ANC', 'Customizable EQ', 'Dual device connection'],
        pros: ['Good noise cancellation', 'Customizable sound', 'Comfortable'],
        cons: ['Average microphone', 'Mostly plastic build'],
        verdict: 'A balanced option with useful features at a competitive price.'
    }
]

export const mockConversation = [
    {
        id: 1,
        sender: 'assistant',
        message: "Hello! I'm Shopping Buddy. Tell me what you're looking for, and I'll help you find the best products.",
        time: '12:01 PM'
    },
    {
        id: 2,
        sender: 'user',
        message: 'Find me good wireless headphones under ₹5,000.',
        time: '12:02 PM'
    },
    {
        id: 3,
        sender: 'assistant',
        message: "I've found some interesting options. I'm comparing their prices, features, ratings and customer feedback now.",
        time: '12:02 PM'
    }
]

export const mockActivities = [
    {
        id: 1,
        title: 'Request received',
        description: 'Shopping query successfully processed',
        status: 'completed',
        time: '12:01:02'
    },
    {
        id: 2,
        title: 'Search Agent',
        description: 'Product search completed',
        status: 'completed',
        time: '12:01:05'
    },
    {
        id: 3,
        title: 'Data Collection',
        description: 'Collected 12 product results',
        status: 'completed',
        time: '12:01:12'
    },
    {
        id: 4,
        title: 'Analysis Agent',
        description: 'Comparing product specifications',
        status: 'running',
        time: 'RUNNING'
    }
]
