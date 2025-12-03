/* ===== GLOBAL CONFIGURATION ===== */
const APP_CONFIG = {
    // Business Information
    BUSINESS_NAME: 'GreenSrot Organics',
    BUSINESS_TAGLINE: 'Gaon ka reliable feedstock aggregator',
    PRIMARY_EMAIL: 'greensrot.organics@gmail.com',
    CONTACT_PHONE: '+91-6393741885',
    WHATSAPP_PHONE: '916393741885',
    
    // API Configuration
    API_BASE_URL: 'https://api.greensrot.com',
    API_VERSION: 'v1',
    MOCK_MODE: true, // Set to false when backend is ready
    
    // URLs
    LOGO_URL: 'assets/logo.png',
    HERO_BG: 'assets/hero-bg.jpg',
    PLACEHOLDER_IMG: 'assets/placeholder.jpg',
    
    // Default Settings
    DEFAULT_CURRENCY: '₹',
    MIN_ORDER_KG: 100,
    MIN_SELL_KG: 100,
    
    // Payment Settings
    DELIVERY_CHARGES: 500,
    GST_PERCENTAGE: 18,
    
    // Service Settings
    SUPPORT_HOURS: '9 AM - 6 PM',
    EMERGENCY_CONTACT: '+91-6393741885',
    
    // Social Media
    WHATSAPP_URL: 'https://wa.me/916393741885',
    FACEBOOK_URL: 'https://facebook.com/greensrot',
    INSTAGRAM_URL: 'https://instagram.com/greensrot',
    TWITTER_URL: 'https://twitter.com/greensrot',
    
    // Mock Data Settings
    MOCK_DELAY: 500, // ms delay for mock API calls
    OFFLINE_STORAGE_KEY: 'greensrot_offline_data'
};

// Make globally available
window.APP_CONFIG = APP_CONFIG;

// Utility functions
window.getApiUrl = function(endpoint) {
    return `${APP_CONFIG.API_BASE_URL}/${APP_CONFIG.API_VERSION}${endpoint}`;
};

window.formatCurrency = function(amount) {
    if (typeof amount !== 'number') amount = parseFloat(amount) || 0;
    return `${APP_CONFIG.DEFAULT_CURRENCY}${amount.toLocaleString('en-IN')}`;
};

window.formatPhoneNumber = function(phone) {
    const cleaned = phone.replace(/\D/g, '');
    if (cleaned.length === 10) {
        return `+91-${cleaned}`;
    }
    return phone;
};

window.formatDate = function(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    });
};

// Initialize offline storage
if (!localStorage.getItem(APP_CONFIG.OFFLINE_STORAGE_KEY)) {
    localStorage.setItem(APP_CONFIG.OFFLINE_STORAGE_KEY, JSON.stringify({
        submissions: [],
        orders: [],
        payments: []
    }));
}