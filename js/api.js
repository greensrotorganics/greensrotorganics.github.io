/* ===== API CONFIGURATION - MIDDLEMAN BUSINESS MODEL ===== */
const CONFIG = {
    BUSINESS_NAME: 'GreenSrot Organics',
    BUSINESS_TAGLINE: 'Gaon ka reliable feedstock aggregator',
    PRIMARY_EMAIL: 'greensrot.organics@gmail.com',
    CONTACT_PHONE: '+91-6393741885',
    WHATSAPP_PHONE: '916393741885',
    API_BASE: 'https://api.greensrot.com/api/v1',
    LOGO_PLACEHOLDER: 'assets/logo.png',
    MOCK_MODE: true,
    RETRY_ATTEMPTS: 2,
    RETRY_DELAY: 1000
};

/* ===== MOCK DATA FOR MIDDLEMAN BUSINESS MODEL ===== */
const MOCK_DATA = {
    // COMPANY PACKAGES (what company sells to buyers)
    company_packages: [
        {
            id: 1,
            uuid: 'GS-PKG-001',
            name: 'Fresh Gobar Premium',
            description: 'Fresh cow dung with high nitrogen content, ideal for biogas plants',
            quantity_kg: 5000,
            available_kg: 3500,
            quality_type: 'fresh',
            base_price_per_kg: 3.5,
            discount_percentage: 10,
            discounted_price_per_kg: 3.15,
            min_order_kg: 100,
            max_order_kg: 5000,
            moisture_range: '60-70%',
            nitrogen_content: 1.8,
            location: 'Haryana Warehouse',
            is_active: true,
            tags: ['premium', 'fresh', 'high_nitrogen'],
            company_notes: 'Direct from GreenSrot Organics warehouses',
            created_at: '2024-01-15T10:30:00Z',
            updated_at: '2024-01-15T10:30:00Z'
        },
        {
            id: 2,
            uuid: 'GS-PKG-002',
            name: 'Composted Organic',
            description: 'Fully composted gobar, ready for organic farming',
            quantity_kg: 3000,
            available_kg: 1800,
            quality_type: 'composted',
            base_price_per_kg: 4.2,
            discount_percentage: 15,
            discounted_price_per_kg: 3.57,
            min_order_kg: 50,
            max_order_kg: 3000,
            moisture_range: '30-40%',
            nitrogen_content: 2.1,
            location: 'Haryana Warehouse',
            is_active: true,
            tags: ['organic', 'composted', 'ready_to_use'],
            company_notes: 'Quality tested and certified',
            created_at: '2024-01-14T14:20:00Z',
            updated_at: '2024-01-14T14:20:00Z'
        }
    ],
    
    // SELLER SUBMISSIONS (farmers selling to company)
    seller_submissions: [
        {
            id: 1,
            uuid: 'SUB-001',
            seller_id: 101,
            seller_name: 'Ram Singh',
            quantity_kg: 2000,
            quality_type: 'fresh',
            moisture_percentage: 65.5,
            pickup_date: '2024-01-20',
            pickup_time: '09:00-12:00',
            location: 'Village A, District Panipat',
            expected_price_per_kg: 2.5,
            status: 'accepted', // pending, accepted, collected, paid, rejected
            actual_collected_kg: 1950,
            actual_price_per_kg: 2.4,
            company_notes: 'Quality approved, paid to seller',
            collection_date: '2024-01-20T10:30:00Z',
            payment_id: 1,
            created_at: '2024-01-18T08:30:00Z',
            updated_at: '2024-01-20T10:45:00Z'
        }
    ],
    
    // BUYER ORDERS (buyers buying from company)
    buyer_orders: [
        {
            id: 1,
            uuid: 'GS-ORD-001',
            buyer_id: 201,
            buyer_name: 'ABC Biogas Plant',
            package_id: 1,
            package_name: 'Fresh Gobar Premium',
            quantity_kg: 2000,
            unit_price: 3.15,
            subtotal: 6300,
            gst_percentage: 18,
            gst_amount: 1134,
            delivery_charges: 500,
            total_amount: 7934,
            discount_amount: 700,
            final_amount: 7234,
            delivery_date: '2024-01-25',
            delivery_address: 'Industrial Area, Panipat, Haryana',
            status: 'confirmed', // pending, confirmed, processing, dispatched, delivered, cancelled
            payment_status: 'paid', // pending, partial, paid, refunded
            company_notes: 'Scheduled for delivery on Jan 25',
            created_at: '2024-01-18T11:30:00Z',
            updated_at: '2024-01-18T11:45:00Z'
        }
    ],
    
    // USER DATA (separated by type)
    users: {
        seller: {
            id: 101,
            email: 'ram.singh@example.com',
            phone: '+919876543210',
            full_name: 'Ram Singh',
            user_type: 'seller',
            location: 'Village A, Panipat',
            daily_capacity_kg: 2000,
            bank_account: 'XXXXXX1234',
            total_earnings: 4800,
            pending_payments: 1200,
            total_sold_kg: 1950,
            rating: 4.5,
            company_notes: 'Reliable supplier'
        },
        buyer: {
            id: 201,
            email: 'orders@abcbiogas.com',
            phone: '+919876543211',
            full_name: 'ABC Biogas Plant',
            user_type: 'buyer',
            business_name: 'ABC Energy Ltd',
            business_address: 'Industrial Area, Panipat',
            gst_number: '27ABCDE1234F1Z5',
            avg_monthly_requirement_kg: 10000,
            total_purchases: 5600,
            outstanding_amount: 0,
            total_spent: 5600,
            rating: 4.8,
            company_notes: 'Regular buyer'
        }
    }
};

/* ===== AUTHENTICATION MANAGEMENT ===== */
class AuthManager {
    constructor() {
        this.token = localStorage.getItem('auth_token');
        this.userData = JSON.parse(localStorage.getItem('user_data') || '{}');
        this.isLoggedIn = !!this.token;
    }
    
    setAuth(token, userData) {
        this.token = token;
        this.userData = userData;
        this.isLoggedIn = true;
        
        localStorage.setItem('auth_token', token);
        localStorage.setItem('user_data', JSON.stringify(userData));
        localStorage.setItem('user_type', userData.user_type);
        localStorage.setItem('user_id', userData.id);
        localStorage.setItem('user_name', userData.full_name);
    }
    
    clearAuth() {
        this.token = null;
        this.userData = {};
        this.isLoggedIn = false;
        
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user_data');
        localStorage.removeItem('user_type');
        localStorage.removeItem('user_id');
        localStorage.removeItem('user_name');
    }
    
    getUserType() {
        return this.userData.user_type || localStorage.getItem('user_type');
    }
    
    getUserId() {
        return this.userData.id || localStorage.getItem('user_id');
    }
    
    getUserName() {
        return this.userData.full_name || localStorage.getItem('user_name');
    }
    
    getAuthHeaders() {
        return {
            'Authorization': `Bearer ${this.token}`,
            'Content-Type': 'application/json'
        };
    }
}

/* ===== API CLIENT - UPDATED FOR MIDDLEMAN MODEL ===== */
class APIClient {
    constructor() {
        this.baseURL = CONFIG.API_BASE;
        this.auth = new AuthManager();
        this.pendingQueue = JSON.parse(localStorage.getItem('pending_submissions') || '[]');
        this.isOnline = navigator.onLine;
        
        window.addEventListener('online', () => {
            this.isOnline = true;
            this.processQueue();
        });
        
        window.addEventListener('offline', () => {
            this.isOnline = false;
        });
        
        if (this.pendingQueue.length > 0 && this.isOnline) {
            setTimeout(() => this.processQueue(), 2000);
        }
    }
    
    async request(endpoint, options = {}) {
        if (CONFIG.MOCK_MODE) {
            return this.mockRequest(endpoint, options);
        }
        
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (this.auth.isLoggedIn && !endpoint.includes('/auth/')) {
            headers['Authorization'] = `Bearer ${this.auth.token}`;
        }
        
        const config = { ...options, headers };
        
        for (let attempt = 0; attempt <= CONFIG.RETRY_ATTEMPTS; attempt++) {
            try {
                const response = await fetch(url, config);
                
                if (response.status === 401) {
                    this.auth.clearAuth();
                    showToast('Session expired. Please login again.', 'error');
                    window.location.href = 'login.html';
                    return;
                }
                
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                }
                
                const data = await response.json();
                
                if (data.success === false) {
                    throw new Error(data.error || 'API request failed');
                }
                
                return data;
            } catch (error) {
                console.error(`Attempt ${attempt + 1} failed:`, error);
                
                if (attempt === CONFIG.RETRY_ATTEMPTS) {
                    if (options.method === 'POST' || options.method === 'PUT') {
                        this.addToQueue(endpoint, options.body, error);
                        throw new Error('Network error. Submission saved locally and will be sent when online.');
                    }
                    throw error;
                }
                
                await this.delay(CONFIG.RETRY_DELAY * (attempt + 1));
            }
        }
    }
    
    mockRequest(endpoint, options) {
        return new Promise((resolve, reject) => {
            setTimeout(() => {
                try {
                    let response;
                    
                    // ===== AUTHENTICATION ENDPOINTS =====
                    if (endpoint.includes('/auth/login')) {
                        const body = JSON.parse(options.body);
                        if (body.email === 'seller@example.com' || body.email === 'ram.singh@example.com') {
                            response = {
                                success: true,
                                data: {
                                    access_token: 'mock_jwt_token_' + Date.now(),
                                    user: MOCK_DATA.users.seller
                                }
                            };
                        } else if (body.email === 'buyer@example.com' || body.email === 'orders@abcbiogas.com') {
                            response = {
                                success: true,
                                data: {
                                    access_token: 'mock_jwt_token_' + Date.now(),
                                    user: MOCK_DATA.users.buyer
                                }
                            };
                        } else {
                            response = {
                                success: false,
                                error: 'Invalid credentials. Use seller@example.com or buyer@example.com'
                            };
                        }
                    }
                    else if (endpoint.includes('/auth/register')) {
                        const body = JSON.parse(options.body);
                        response = {
                            success: true,
                            data: {
                                user_id: Date.now(),
                                ...body,
                                is_verified: false
                            },
                            message: 'Registration successful. Please verify your email.'
                        };
                    }
                    
                    // ===== PUBLIC ENDPOINTS (No auth required) =====
                    else if (endpoint.includes('/public/packages') && options.method === 'GET') {
                        // Public packages view (prices hidden if not logged in as buyer)
                        let packages = MOCK_DATA.company_packages.map(pkg => ({
                            ...pkg,
                            // Hide prices from non-buyers
                            base_price_per_kg: this.auth.getUserType() === 'buyer' ? pkg.base_price_per_kg : null,
                            discounted_price_per_kg: this.auth.getUserType() === 'buyer' ? pkg.discounted_price_per_kg : null
                        }));
                        
                        const url = new URL(endpoint, 'http://localhost');
                        const params = Object.fromEntries(url.searchParams);
                        
                        // Apply filters
                        if (params.quality) {
                            packages = packages.filter(p => p.quality_type === params.quality);
                        }
                        if (params.min_price && this.auth.getUserType() === 'buyer') {
                            packages = packages.filter(p => p.discounted_price_per_kg >= parseFloat(params.min_price));
                        }
                        if (params.max_price && this.auth.getUserType() === 'buyer') {
                            packages = packages.filter(p => p.discounted_price_per_kg <= parseFloat(params.max_price));
                        }
                        if (params.min_qty) {
                            packages = packages.filter(p => p.available_kg >= parseFloat(params.min_qty));
                        }
                        
                        // Apply sorting
                        if (params.sort_by) {
                            switch (params.sort_by) {
                                case 'price_asc':
                                    packages.sort((a, b) => (a.discounted_price_per_kg || 0) - (b.discounted_price_per_kg || 0));
                                    break;
                                case 'price_desc':
                                    packages.sort((a, b) => (b.discounted_price_per_kg || 0) - (a.discounted_price_per_kg || 0));
                                    break;
                                case 'quantity_desc':
                                    packages.sort((a, b) => b.available_kg - a.available_kg);
                                    break;
                                case 'discount_desc':
                                    packages.sort((a, b) => b.discount_percentage - a.discount_percentage);
                                    break;
                                case 'newest':
                                    packages.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
                                    break;
                            }
                        }
                        
                        // Pagination
                        const page = parseInt(params.page) || 1;
                        const limit = parseInt(params.limit) || 12;
                        const startIndex = (page - 1) * limit;
                        const endIndex = startIndex + limit;
                        const paginatedPackages = packages.slice(startIndex, endIndex);
                        
                        response = {
                            success: true,
                            data: paginatedPackages,
                            meta: {
                                page: page,
                                limit: limit,
                                total: packages.length,
                                total_pages: Math.ceil(packages.length / limit)
                            }
                        };
                    }
                    else if (endpoint.includes('/public/contact')) {
                        response = {
                            success: true,
                            message: 'Thank you for contacting us. We will respond within 24 hours.'
                        };
                    }
                    
                    // ===== SELLER ENDPOINTS (requires seller auth) =====
                    else if (endpoint.includes('/seller/') && this.auth.getUserType() !== 'seller') {
                        response = {
                            success: false,
                            error: 'Access denied. Seller account required.'
                        };
                    }
                    else if (endpoint.includes('/seller/stats')) {
                        response = {
                            success: true,
                            data: {
                                total_earnings: MOCK_DATA.users.seller.total_earnings,
                                pending_payments: MOCK_DATA.users.seller.pending_payments,
                                total_sold_kg: MOCK_DATA.users.seller.total_sold_kg,
                                pending_submissions: MOCK_DATA.seller_submissions.filter(s => s.status === 'pending').length,
                                monthly_average: 24000,
                                last_payment: 4800,
                                next_pickup_date: '2024-01-22',
                                rating: MOCK_DATA.users.seller.rating
                            }
                        };
                    }
                    else if (endpoint.includes('/seller/submissions')) {
                        const submissions = MOCK_DATA.seller_submissions
                            .filter(s => s.seller_id === this.auth.getUserId())
                            .slice(0, 5);
                        response = {
                            success: true,
                            data: submissions
                        };
                    }
                    else if (endpoint.includes('/seller/profile')) {
                        response = {
                            success: true,
                            data: MOCK_DATA.users.seller
                        };
                    }
                    else if (endpoint.includes('/seller/submissions') && options.method === 'POST') {
                        response = {
                            success: true,
                            data: {
                                submission_id: Date.now(),
                                status: 'pending'
                            },
                            message: 'Submission received. We will contact you for pickup.'
                        };
                    }
                    
                    // ===== BUYER ENDPOINTS (requires buyer auth) =====
                    else if (endpoint.includes('/buyer/') && this.auth.getUserType() !== 'buyer') {
                        response = {
                            success: false,
                            error: 'Access denied. Buyer account required.'
                        };
                    }
                    else if (endpoint.includes('/buyer/stats')) {
                        response = {
                            success: true,
                            data: {
                                total_purchases: MOCK_DATA.users.buyer.total_purchases,
                                pending_orders: 1,
                                total_spent: MOCK_DATA.users.buyer.total_spent,
                                outstanding_amount: MOCK_DATA.users.buyer.outstanding_amount,
                                monthly_average: 28000,
                                last_order_amount: 5600,
                                next_delivery_date: '2024-01-25',
                                rating: MOCK_DATA.users.buyer.rating
                            }
                        };
                    }
                    else if (endpoint.includes('/buyer/orders')) {
                        if (options.method === 'GET') {
                            response = {
                                success: true,
                                data: MOCK_DATA.buyer_orders.filter(o => o.buyer_id === this.auth.getUserId())
                            };
                        } else if (options.method === 'POST') {
                            response = {
                                success: true,
                                data: {
                                    order_id: Date.now(),
                                    ...JSON.parse(options.body),
                                    status: 'confirmed',
                                    created_at: new Date().toISOString()
                                },
                                message: 'Order placed successfully'
                            };
                        }
                    }
                    else if (endpoint.includes('/buyer/profile')) {
                        response = {
                            success: true,
                            data: MOCK_DATA.users.buyer
                        };
                    }
                    else if (endpoint.includes('/buyer/packages')) {
                        response = {
                            success: true,
                            data: MOCK_DATA.company_packages
                        };
                    }
                    
                    // ===== DEFAULT RESPONSE =====
                    else {
                        response = {
                            success: false,
                            error: `Endpoint not implemented: ${endpoint}`
                        };
                    }
                    
                    resolve(response);
                } catch (error) {
                    reject(error);
                }
            }, 500);
        });
    }
    
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    addToQueue(endpoint, body, error) {
        const submission = {
            endpoint,
            body: typeof body === 'string' ? JSON.parse(body) : body,
            timestamp: new Date().toISOString(),
            attempts: 0,
            lastError: error.message
        };
        
        this.pendingQueue.push(submission);
        localStorage.setItem('pending_submissions', JSON.stringify(this.pendingQueue));
        
        this.showToast('Submission saved locally. Will retry when online.', 'warning');
    }
    
    async processQueue() {
        if (!this.isOnline || this.pendingQueue.length === 0) return;
        
        const successful = [];
        
        for (let i = 0; i < this.pendingQueue.length; i++) {
            const item = this.pendingQueue[i];
            
            try {
                await this.request(item.endpoint, {
                    method: 'POST',
                    body: JSON.stringify(item.body)
                });
                
                successful.push(i);
                item.attempts++;
                
                if (item.attempts > 0) {
                    this.showToast('Previously saved submission sent successfully!', 'success');
                }
            } catch (error) {
                console.error('Failed to send queued submission:', error);
                item.attempts++;
                item.lastError = error.message;
                
                if (item.attempts >= 5) {
                    successful.push(i);
                    this.showToast('Removed old submission after multiple failed attempts', 'error');
                }
            }
        }
        
        if (successful.length > 0) {
            successful.sort((a, b) => b - a).forEach(index => {
                this.pendingQueue.splice(index, 1);
            });
            
            localStorage.setItem('pending_submissions', JSON.stringify(this.pendingQueue));
        }
    }
    
    showToast(message, type = 'info') {
        if (window.showToast) {
            window.showToast(message, type);
        } else {
            console.log(`${type.toUpperCase()}: ${message}`);
        }
    }
    
    /* ===== AUTHENTICATION METHODS ===== */
    async login(credentials) {
        try {
            const response = await this.request('/auth/login', {
                method: 'POST',
                body: JSON.stringify(credentials)
            });
            
            if (response.success && response.data.access_token) {
                this.auth.setAuth(response.data.access_token, response.data.user);
            }
            
            return response;
        } catch (error) {
            console.error('Login error:', error);
            throw error;
        }
    }
    
    async register(userData) {
        return this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify(userData)
        });
    }
    
    logout() {
        this.auth.clearAuth();
    }
    
    /* ===== PUBLIC METHODS ===== */
    async getPublicPackages(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/public/packages${query ? '?' + query : ''}`);
    }
    
    async contactUs(contactData) {
        return this.request('/public/contact', {
            method: 'POST',
            body: JSON.stringify(contactData)
        });
    }
    
    /* ===== SELLER METHODS ===== */
    async getSellerStats() {
        return this.request('/seller/stats');
    }
    
    async getSellerSubmissions(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/seller/submissions${query ? '?' + query : ''}`);
    }
    
    async getSellerProfile() {
        return this.request('/seller/profile');
    }
    
    async submitGobarOffer(offerData) {
        return this.request('/seller/submissions', {
            method: 'POST',
            body: JSON.stringify(offerData)
        });
    }
    
    /* ===== BUYER METHODS ===== */
    async getBuyerStats() {
        return this.request('/buyer/stats');
    }
    
    async getBuyerOrders(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/buyer/orders${query ? '?' + query : ''}`);
    }
    
    async getBuyerProfile() {
        return this.request('/buyer/profile');
    }
    
    async getBuyerPackages() {
        return this.request('/buyer/packages');
    }
    
    async placeOrder(orderData) {
        return this.request('/buyer/orders', {
            method: 'POST',
            body: JSON.stringify(orderData)
        });
    }
    
    /* ===== UTILITY METHODS ===== */
    isAuthenticated() {
        return this.auth.isLoggedIn;
    }
    
    getUserType() {
        return this.auth.getUserType();
    }
    
    getUserId() {
        return this.auth.getUserId();
    }
    
    getUserName() {
        return this.auth.getUserName();
    }
    
    getAuthToken() {
        return this.auth.token;
    }
}

// Initialize and export API client
const api = new APIClient();
window.API = api;
window.CONFIG = CONFIG;
window.AuthManager = api.auth;

if (CONFIG.MOCK_MODE) {
    console.log('API running in MOCK MODE - Middleman Business Model');
}