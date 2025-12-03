/* ===== BUYER DASHBOARD - MIDDLEMAN MODEL ===== */
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in and is a buyer
    if (!API.isAuthenticated() || API.getUserType() !== 'buyer') {
        window.location.href = 'login.html';
        return;
    }
    
    initBuyerDashboard();
});

async function initBuyerDashboard() {
    try {
        // Load buyer stats
        const statsResponse = await API.getBuyerStats();
        if (statsResponse.success) {
            renderBuyerStats(statsResponse.data);
        }
        
        // Load buyer orders
        const ordersResponse = await API.getBuyerOrders();
        if (ordersResponse.success) {
            renderBuyerOrders(ordersResponse.data);
        }
        
        // Load buyer profile
        const profileResponse = await API.getBuyerProfile();
        if (profileResponse.success) {
            renderBuyerProfile(profileResponse.data);
        }
        
        // Update welcome message
        const userName = API.getUserName();
        const welcomeElement = document.getElementById('buyer-welcome');
        if (welcomeElement) {
            welcomeElement.textContent = `Welcome, ${userName || 'Buyer'}`;
        }
        
    } catch (error) {
        console.error('Error loading buyer dashboard:', error);
        showToast('Failed to load dashboard data. Please try again.', 'error');
    }
}

function renderBuyerStats(stats) {
    // Update stats cards
    const statsElements = {
        'total-purchases': stats.total_purchases ? `${stats.total_purchases.toLocaleString('en-IN')} kg` : '0 kg',
        'pending-orders': stats.pending_orders || 0,
        'total-spent': stats.total_spent ? `₹${stats.total_spent.toLocaleString('en-IN')}` : '₹0',
        'outstanding-amount': stats.outstanding_amount ? `₹${stats.outstanding_amount.toLocaleString('en-IN')}` : '₹0',
        'monthly-average': stats.monthly_average ? `₹${stats.monthly_average.toLocaleString('en-IN')}` : '₹0',
        'last-order': stats.last_order_amount ? `₹${stats.last_order_amount.toLocaleString('en-IN')}` : '₹0',
        'rating': stats.rating || '0.0'
    };
    
    Object.entries(statsElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
    
    // Update next delivery
    const nextDeliveryElement = document.getElementById('next-delivery-date');
    if (nextDeliveryElement && stats.next_delivery_date) {
        nextDeliveryElement.textContent = formatDate(stats.next_delivery_date);
    }
}

function renderBuyerOrders(orders) {
    const ordersTable = document.getElementById('orders-table');
    if (!ordersTable) return;
    
    if (orders.length === 0) {
        ordersTable.innerHTML = `
            <tr>
                <td colspan="8" class="text-center" style="padding: var(--spacing-xl);">
                    <div class="empty-state">
                        <div class="empty-icon">📦</div>
                        <h4>No Orders Yet</h4>
                        <p>Place your first order to get started.</p>
                        <a href="packages.html" class="btn btn-primary btn-small">Browse Packages</a>
                    </div>
                </td>
            </tr>
        `;
        return;
    }
    
    let tableHTML = '';
    
    orders.forEach(order => {
        const statusClass = getOrderStatusClass(order.status);
        const paymentClass = getPaymentStatusClass(order.payment_status);
        const date = formatDate(order.delivery_date || order.created_at);
        
        tableHTML += `
            <tr>
                <td>${order.uuid || 'N/A'}</td>
                <td>${date}</td>
                <td>${order.package_name || 'N/A'}</td>
                <td>${order.quantity_kg ? order.quantity_kg.toLocaleString('en-IN') + ' kg' : 'N/A'}</td>
                <td>${order.unit_price ? '₹' + order.unit_price.toFixed(2) + '/kg' : 'N/A'}</td>
                <td>${order.final_amount ? '₹' + order.final_amount.toLocaleString('en-IN') : 'N/A'}</td>
                <td>
                    <span class="status-badge ${statusClass}">
                        ${order.status || 'pending'}
                    </span>
                </td>
                <td>
                    <span class="payment-badge ${paymentClass}">
                        ${order.payment_status || 'pending'}
                    </span>
                </td>
            </tr>
        `;
    });
    
    ordersTable.innerHTML = tableHTML;
}

function renderBuyerProfile(profile) {
    // Update profile information
    const profileElements = {
        'profile-name': profile.full_name || 'N/A',
        'profile-email': profile.email || 'N/A',
        'profile-phone': profile.phone || 'N/A',
        'profile-business': profile.business_name || 'N/A',
        'profile-address': profile.business_address || 'N/A',
        'profile-gst': profile.gst_number || 'Not provided',
        'profile-avg-requirement': profile.avg_monthly_requirement_kg ? 
            profile.avg_monthly_requirement_kg.toLocaleString('en-IN') + ' kg/month' : 'N/A',
        'profile-rating': profile.rating || '0.0'
    };
    
    Object.entries(profileElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

function getOrderStatusClass(status) {
    switch (status?.toLowerCase()) {
        case 'delivered':
        case 'completed':
            return 'status-success';
        case 'confirmed':
        case 'processing':
        case 'dispatched':
            return 'status-warning';
        case 'pending':
            return 'status-info';
        case 'cancelled':
        case 'rejected':
            return 'status-error';
        default:
            return 'status-info';
    }
}

function getPaymentStatusClass(status) {
    switch (status?.toLowerCase()) {
        case 'paid':
        case 'completed':
            return 'payment-success';
        case 'partial':
            return 'payment-warning';
        case 'pending':
            return 'payment-info';
        case 'refunded':
        case 'failed':
            return 'payment-error';
        default:
            return 'payment-info';
    }
}

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-IN', {
            day: '2-digit',
            month: 'short',
            year: 'numeric'
        });
    } catch (error) {
        return dateString;
    }
}

// Export functions
window.initBuyerDashboard = initBuyerDashboard;