/* ===== SELLER DASHBOARD - MIDDLEMAN MODEL ===== */
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in and is a seller
    if (!API.isAuthenticated() || API.getUserType() !== 'seller') {
        window.location.href = 'login.html';
        return;
    }
    
    initSellerDashboard();
});

async function initSellerDashboard() {
    try {
        // Load seller stats
        const statsResponse = await API.getSellerStats();
        if (statsResponse.success) {
            renderSellerStats(statsResponse.data);
        }
        
        // Load seller submissions
        const submissionsResponse = await API.getSellerSubmissions();
        if (submissionsResponse.success) {
            renderSellerSubmissions(submissionsResponse.data);
        }
        
        // Load seller profile
        const profileResponse = await API.getSellerProfile();
        if (profileResponse.success) {
            renderSellerProfile(profileResponse.data);
        }
        
        // Update welcome message
        const userName = API.getUserName();
        const welcomeElement = document.getElementById('seller-welcome');
        if (welcomeElement) {
            welcomeElement.textContent = `Welcome, ${userName || 'Seller'}`;
        }
        
    } catch (error) {
        console.error('Error loading seller dashboard:', error);
        showToast('Failed to load dashboard data. Please try again.', 'error');
    }
}

function renderSellerStats(stats) {
    // Update stats cards
    const statsElements = {
        'total-earnings': stats.total_earnings ? `₹${stats.total_earnings.toLocaleString('en-IN')}` : '₹0',
        'pending-payments': stats.pending_payments ? `₹${stats.pending_payments.toLocaleString('en-IN')}` : '₹0',
        'total-sold': stats.total_sold_kg ? `${stats.total_sold_kg.toLocaleString('en-IN')} kg` : '0 kg',
        'pending-submissions': stats.pending_submissions || 0,
        'monthly-average': stats.monthly_average ? `₹${stats.monthly_average.toLocaleString('en-IN')}` : '₹0',
        'last-payment': stats.last_payment ? `₹${stats.last_payment.toLocaleString('en-IN')}` : '₹0',
        'rating': stats.rating || '0.0'
    };
    
    Object.entries(statsElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
    
    // Update next pickup
    const nextPickupElement = document.getElementById('next-pickup-date');
    if (nextPickupElement && stats.next_pickup_date) {
        nextPickupElement.textContent = formatDate(stats.next_pickup_date);
    }
}

function renderSellerSubmissions(submissions) {
    const submissionsTable = document.getElementById('submissions-table');
    if (!submissionsTable) return;
    
    if (submissions.length === 0) {
        submissionsTable.innerHTML = `
            <tr>
                <td colspan="7" class="text-center" style="padding: var(--spacing-xl);">
                    <div class="empty-state">
                        <div class="empty-icon">📤</div>
                        <h4>No Submissions Yet</h4>
                        <p>Submit your first gobar offer to get started.</p>
                        <a href="new-submission.html" class="btn btn-primary btn-small">New Submission</a>
                    </div>
                </td>
            </tr>
        `;
        return;
    }
    
    let tableHTML = '';
    
    submissions.forEach(submission => {
        const statusClass = getStatusClass(submission.status);
        const date = formatDate(submission.pickup_date || submission.created_at);
        
        tableHTML += `
            <tr>
                <td>${submission.uuid || 'N/A'}</td>
                <td>${date}</td>
                <td>${submission.quantity_kg ? submission.quantity_kg.toLocaleString('en-IN') + ' kg' : 'N/A'}</td>
                <td>${submission.quality_type || 'N/A'}</td>
                <td>
                    <span class="status-badge ${statusClass}">
                        ${submission.status || 'pending'}
                    </span>
                </td>
                <td>${submission.expected_price_per_kg ? '₹' + submission.expected_price_per_kg : 'N/A'}</td>
                <td>${submission.actual_price_per_kg ? '₹' + submission.actual_price_per_kg : 'Pending'}</td>
            </tr>
        `;
    });
    
    submissionsTable.innerHTML = tableHTML;
}

function renderSellerProfile(profile) {
    // Update profile information
    const profileElements = {
        'profile-name': profile.full_name || 'N/A',
        'profile-email': profile.email || 'N/A',
        'profile-phone': profile.phone || 'N/A',
        'profile-location': profile.location || 'N/A',
        'profile-capacity': profile.daily_capacity_kg ? profile.daily_capacity_kg.toLocaleString('en-IN') + ' kg/day' : 'N/A',
        'profile-rating': profile.rating || '0.0',
        'profile-bank': profile.bank_account ? 'XXXXXX' + profile.bank_account.slice(-4) : 'Not provided'
    };
    
    Object.entries(profileElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

function getStatusClass(status) {
    switch (status?.toLowerCase()) {
        case 'accepted':
        case 'collected':
        case 'paid':
        case 'delivered':
            return 'status-success';
        case 'pending':
        case 'processing':
            return 'status-warning';
        case 'rejected':
        case 'cancelled':
            return 'status-error';
        default:
            return 'status-info';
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
window.initSellerDashboard = initSellerDashboard;