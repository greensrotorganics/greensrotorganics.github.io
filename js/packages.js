/* ===== PACKAGES PAGE HANDLING - MIDDLEMAN MODEL ===== */
document.addEventListener('DOMContentLoaded', function() {
    initPackagesPage();
});

function initPackagesPage() {
    let currentPage = 1;
    let currentFilters = {
        quality: '',
        min_price: '',
        max_price: '',
        min_qty: '',
        sort_by: 'newest'
    };
    
    // Load packages data
    loadPackages(currentPage, currentFilters);
    
    // Setup filter form
    const filterForm = document.getElementById('packages-filters');
    if (filterForm) {
        filterForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            currentFilters = {
                quality: document.getElementById('filter-quality').value,
                min_price: document.getElementById('filter-min-price').value,
                max_price: document.getElementById('filter-max-price').value,
                min_qty: document.getElementById('filter-min-qty').value,
                sort_by: document.getElementById('filter-sort').value
            };
            
            currentPage = 1;
            loadPackages(currentPage, currentFilters);
        });
        
        // Reset filters
        const resetBtn = document.getElementById('reset-filters');
        if (resetBtn) {
            resetBtn.addEventListener('click', function() {
                filterForm.reset();
                currentFilters = {
                    quality: '',
                    min_price: '',
                    max_price: '',
                    min_qty: '',
                    sort_by: 'newest'
                };
                currentPage = 1;
                loadPackages(currentPage, currentFilters);
            });
        }
    }
    
    // Check user type for price display
    checkPriceVisibility();
}

async function loadPackages(page = 1, filters = {}) {
    const loadingElement = document.getElementById('packages-loading');
    const packagesContainer = document.getElementById('packages-container');
    const paginationContainer = document.getElementById('pagination');
    
    if (loadingElement) loadingElement.style.display = 'block';
    if (packagesContainer) packagesContainer.innerHTML = '';
    if (paginationContainer) paginationContainer.innerHTML = '';
    
    try {
        // Build query parameters
        const params = {
            page: page,
            limit: 12,
            ...filters
        };
        
        // Remove empty filters
        Object.keys(params).forEach(key => {
            if (params[key] === '' || params[key] === null || params[key] === undefined) {
                delete params[key];
            }
        });
        
        // Fetch packages data
        const response = await API.getPublicPackages(params);
        
        if (response.success && response.data) {
            renderPackagesGrid(response.data);
            
            // Render pagination if we have meta data
            if (response.meta && paginationContainer) {
                const totalPages = Math.ceil(response.meta.total / response.meta.limit);
                if (totalPages > 1) {
                    renderPagination(page, totalPages, paginationContainer);
                }
            }
        } else {
            throw new Error('Failed to load packages');
        }
    } catch (error) {
        console.error('Error loading packages:', error);
        showToast('Failed to load packages. Please try again.', 'error');
        
        // Show empty state
        if (packagesContainer) {
            packagesContainer.innerHTML = `
                <div class="empty-state" style="grid-column: 1 / -1;">
                    <div class="empty-icon">📦</div>
                    <h3>No Packages Available</h3>
                    <p>Check back later or contact us for availability.</p>
                </div>
            `;
        }
    } finally {
        if (loadingElement) loadingElement.style.display = 'none';
    }
}

function renderPackagesGrid(packages) {
    const container = document.getElementById('packages-container');
    
    if (!container) return;
    
    if (packages.length === 0) {
        container.innerHTML = `
            <div class="empty-state" style="grid-column: 1 / -1;">
                <div class="empty-icon">🔍</div>
                <h3>No Packages Found</h3>
                <p>Try adjusting your filters or check back later for new packages.</p>
            </div>
        `;
        return;
    }
    
    const isBuyer = API.getUserType() === 'buyer';
    const isLoggedIn = API.isAuthenticated();
    
    let gridHTML = '';
    
    packages.forEach((pkg, index) => {
        const qualityClass = getQualityClass(pkg.quality_type);
        const discountBadge = pkg.discount_percentage > 0 ? 
            `<span class="discount-badge">${pkg.discount_percentage}% OFF</span>` : '';
        
        const saveAmount = pkg.discount_percentage > 0 ? 
            Math.round(pkg.quantity_kg * pkg.base_price_per_kg * pkg.discount_percentage / 100) : 0;
        
        // Price display logic based on user type
        let priceDisplay;
        if (isBuyer) {
            // Show prices to buyers
            priceDisplay = `
                <div class="price">
                    <span class="original-price">₹${pkg.base_price_per_kg?.toFixed(2) || '0.00'}/kg</span>
                    <span class="final-price">₹${pkg.discounted_price_per_kg?.toFixed(2) || '0.00'}/kg</span>
                </div>
                ${pkg.discount_percentage > 0 ? `
                    <div class="savings">
                        <span>Save up to ₹${saveAmount.toLocaleString()} on full package</span>
                    </div>
                ` : ''}
            `;
        } else if (isLoggedIn && API.getUserType() === 'seller') {
            // Sellers can see package info but not buy
            priceDisplay = `
                <div class="price">
                    <span class="final-price">Available to buyers only</span>
                </div>
                <div class="savings">
                    <span>You are registered as a seller</span>
                </div>
            `;
        } else {
            // Not logged in or other users
            priceDisplay = `
                <div class="price">
                    <span class="final-price">Login as buyer to see prices</span>
                </div>
                <div class="savings">
                    <span>Register as buyer for bulk discounts</span>
                </div>
            `;
        }
        
        // Action buttons based on user type
        let actionButtons;
        if (isBuyer) {
            actionButtons = `
                <button class="btn btn-primary btn-order" data-id="${pkg.id}">
                    Order Now
                </button>
                <button class="btn btn-outline btn-quote" data-id="${pkg.id}">
                    Request Quote
                </button>
            `;
        } else if (isLoggedIn && API.getUserType() === 'seller') {
            actionButtons = `
                <button class="btn btn-outline" disabled>
                    Seller Account
                </button>
                <button class="btn btn-outline" onclick="window.location.href='supplier.html'">
                    Sell to Us
                </button>
            `;
        } else {
            actionButtons = `
                <button class="btn btn-primary" onclick="window.location.href='login.html'">
                    Login to Order
                </button>
                <button class="btn btn-outline" onclick="window.location.href='buyer.html'">
                    Request Quote
                </button>
            `;
        }
        
        gridHTML += `
            <div class="package-card" data-id="${pkg.id}">
                ${discountBadge}
                <div class="package-header">
                    <h3 class="package-title">${pkg.name || pkg.package_name}</h3>
                    <span class="quality-badge ${qualityClass}">${pkg.quality_type}</span>
                </div>
                
                <div class="package-details">
                    <div class="detail-item">
                        <span class="detail-label">Available Quantity:</span>
                        <span class="detail-value">${pkg.available_kg.toLocaleString()} kg</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Min Order:</span>
                        <span class="detail-value">${pkg.min_order_kg.toLocaleString()} kg</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Quality:</span>
                        <span class="detail-value">${pkg.quality_type.charAt(0).toUpperCase() + pkg.quality_type.slice(1)}</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Location:</span>
                        <span class="detail-value">${pkg.location}</span>
                    </div>
                    <div class="detail-item">
                        <span class="detail-label">Source:</span>
                        <span class="detail-value">GreenSrot Organics</span>
                    </div>
                </div>
                
                <div class="package-pricing">
                    ${priceDisplay}
                </div>
                
                <div class="package-actions">
                    ${actionButtons}
                </div>
                
                ${pkg.tags && pkg.tags.length > 0 ? `
                    <div class="package-tags">
                        ${pkg.tags.map(tag => `<span class="tag">${tag}</span>`).join('')}
                    </div>
                ` : ''}
                
                <div class="company-note">
                    <small>Package ID: ${pkg.uuid} • Sold by GreenSrot Organics</small>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = gridHTML;
    
    // Add event listeners to buttons
    setTimeout(() => {
        document.querySelectorAll('.btn-order').forEach(btn => {
            btn.addEventListener('click', function() {
                const packageId = this.dataset.id;
                if (API.getUserType() === 'buyer') {
                    openOrderModal(packageId);
                } else {
                    showToast('Please login as a buyer to place orders', 'warning');
                    window.location.href = 'login.html';
                }
            });
        });
        
        document.querySelectorAll('.btn-quote').forEach(btn => {
            btn.addEventListener('click', function() {
                const packageId = this.dataset.id;
                window.location.href = `buyer.html?package=${packageId}`;
            });
        });
    }, 100);
}

function renderPagination(currentPage, totalPages, container) {
    let paginationHTML = '<div class="pagination">';
    
    // Previous button
    if (currentPage > 1) {
        paginationHTML += `<button class="pagination-btn" data-page="${currentPage - 1}">← Previous</button>`;
    }
    
    // Page numbers
    const maxVisible = 5;
    let start = Math.max(1, currentPage - Math.floor(maxVisible / 2));
    let end = Math.min(totalPages, start + maxVisible - 1);
    
    // Adjust start if we're near the end
    if (end - start + 1 < maxVisible) {
        start = Math.max(1, end - maxVisible + 1);
    }
    
    if (start > 1) {
        paginationHTML += `<button class="pagination-btn" data-page="1">1</button>`;
        if (start > 2) paginationHTML += '<span class="pagination-ellipsis">...</span>';
    }
    
    for (let i = start; i <= end; i++) {
        if (i === currentPage) {
            paginationHTML += `<button class="pagination-btn active" data-page="${i}">${i}</button>`;
        } else {
            paginationHTML += `<button class="pagination-btn" data-page="${i}">${i}</button>`;
        }
    }
    
    if (end < totalPages) {
        if (end < totalPages - 1) paginationHTML += '<span class="pagination-ellipsis">...</span>';
        paginationHTML += `<button class="pagination-btn" data-page="${totalPages}">${totalPages}</button>`;
    }
    
    // Next button
    if (currentPage < totalPages) {
        paginationHTML += `<button class="pagination-btn" data-page="${currentPage + 1}">Next →</button>`;
    }
    
    paginationHTML += '</div>';
    container.innerHTML = paginationHTML;
    
    // Add event listeners
    container.querySelectorAll('.pagination-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const page = parseInt(this.dataset.page);
            loadPackages(page, window.currentFilters || {});
        });
    });
}

function getQualityClass(quality) {
    switch (quality?.toLowerCase()) {
        case 'fresh':
            return 'quality-fresh';
        case 'composted':
            return 'quality-composted';
        case 'semi-composted':
            return 'quality-semi';
        case 'dry':
            return 'quality-dry';
        default:
            return 'quality-other';
    }
}

function checkPriceVisibility() {
    const isBuyer = API.getUserType() === 'buyer';
    
    // Show/hide price filters based on user type
    const priceFilters = document.querySelectorAll('#filter-min-price, #filter-max-price');
    priceFilters.forEach(filter => {
        if (!isBuyer) {
            filter.disabled = true;
            filter.placeholder = 'Login as buyer';
        }
    });
    
    // Update filter labels
    const priceLabels = document.querySelectorAll('label[for="filter-min-price"], label[for="filter-max-price"]');
    if (!isBuyer) {
        priceLabels.forEach(label => {
            label.innerHTML += ' <small>(Buyer login required)</small>';
        });
    }
}

function openOrderModal(packageId) {
    showToast('Order modal would open for package: ' + packageId, 'info');
    // Implement modal opening logic here
}

// Export functions
window.loadPackages = loadPackages;