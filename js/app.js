// Add to top of app.js
document.addEventListener('DOMContentLoaded', function() {
    // Initialize all core functionality
    initCoreFeatures();
    
    // Initialize navigation based on login status
    updateNavigation();
    
    // Update online status
    updateOnlineStatus();
    window.addEventListener('online', updateOnlineStatus);
    window.addEventListener('offline', updateOnlineStatus);
});

function initCoreFeatures() {
    // Initialize mobile navigation
    initMobileNav();
    
    // Initialize current year in footer
    initCurrentYear();
    
    // Initialize contact info
    initContactInfo();
    
    // Initialize toast system
    initToastSystem();
    
    // Initialize WhatsApp button
    initWhatsAppButton();
    
    // Initialize all tooltips
    initTooltips();
    
    // Initialize lazy loading for images
    initLazyLoading();
    
    // Initialize form validations
    initFormValidations();
    
    // Update user status if logged in
    updateUserStatus();
}

/* ===== MOBILE NAVIGATION ===== */
function initMobileNav() {
    const navToggle = document.querySelector('.nav-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            navToggle.innerHTML = navMenu.classList.contains('active') ? 
                '✕' : '☰';
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!navToggle.contains(event.target) && !navMenu.contains(event.target)) {
                navMenu.classList.remove('active');
                navToggle.innerHTML = '☰';
            }
        });
        
        // Close menu when clicking a link
        navMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navMenu.classList.remove('active');
                navToggle.innerHTML = '☰';
            });
        });
    }
}

/* ===== NAVIGATION UPDATE BASED ON USER TYPE ===== */
function updateNavigation() {
    const navMenu = document.querySelector('.nav-menu');
    if (!navMenu) return;
    
    const isLoggedIn = API.isAuthenticated();
    const userType = API.getUserType();
    const currentPage = window.location.pathname.split('/').pop();
    
    // Clear existing menu
    navMenu.innerHTML = '';
    
    // Common links for all users
    const commonLinks = [
        { href: 'index.html', text: 'Home' }
    ];
    
    let userSpecificLinks = [];
    
    if (isLoggedIn) {
        if (userType === 'seller') {
            userSpecificLinks = [
                { href: 'seller-dashboard.html', text: 'Dashboard' },
                { href: 'new-submission.html', text: 'New Submission' },
                { href: 'packages.html', text: 'View Packages' },
                { href: '#', text: 'Logout', onclick: 'logout()', class: 'logout-btn' }
            ];
        } else if (userType === 'buyer') {
            userSpecificLinks = [
                { href: 'buyer-dashboard.html', text: 'Dashboard' },
                { href: 'packages.html', text: 'Buy Packages' },
                { href: '#', text: 'My Orders', onclick: 'viewOrders()' },
                { href: '#', text: 'Logout', onclick: 'logout()', class: 'logout-btn' }
            ];
        }
    } else {
        userSpecificLinks = [
            { href: 'supplier.html', text: 'Become a Supplier' },
            { href: 'packages.html', text: 'View Packages' },
            { href: 'buyer.html', text: 'Request Quote' },
            { href: 'login.html', text: 'Login' }
        ];
    }
    
    // Combine and create menu items
    [...commonLinks, ...userSpecificLinks].forEach(link => {
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = link.href;
        a.textContent = link.text;
        
        if (link.onclick) {
            a.setAttribute('onclick', link.onclick);
        }
        
        if (link.class) {
            a.classList.add(link.class);
        }
        
        // Add active class if current page
        if (currentPage === link.href || 
            (currentPage === '' && link.href === 'index.html') ||
            (currentPage === 'index.html' && link.href === 'index.html')) {
            a.classList.add('active');
        }
        
        li.appendChild(a);
        navMenu.appendChild(li);
    });
}

/* ===== CURRENT YEAR IN FOOTER ===== */
function initCurrentYear() {
    const yearElements = document.querySelectorAll('.current-year');
    const currentYear = new Date().getFullYear();
    
    yearElements.forEach(element => {
        element.textContent = currentYear;
    });
}

/* ===== CONTACT INFO POPULATION ===== */
function initContactInfo() {
    // Update business name
    const businessNameElements = document.querySelectorAll('.business-name');
    businessNameElements.forEach(el => {
        el.textContent = CONFIG.BUSINESS_NAME;
    });
    
    // Update business tagline
    const taglineElements = document.querySelectorAll('.business-tagline');
    taglineElements.forEach(el => {
        el.textContent = CONFIG.BUSINESS_TAGLINE;
    });
    
    // Update email
    const emailElements = document.querySelectorAll('.contact-email a, .primary-email');
    emailElements.forEach(el => {
        el.textContent = CONFIG.PRIMARY_EMAIL;
        el.href = `mailto:${CONFIG.PRIMARY_EMAIL}`;
    });
    
    // Update phone
    const phoneElements = document.querySelectorAll('.contact-phone a, .contact-phone');
    phoneElements.forEach(el => {
        el.textContent = CONFIG.CONTACT_PHONE;
        el.href = `tel:${CONFIG.CONTACT_PHONE.replace(/\s+/g, '')}`;
    });
    
    // Update logo
    const logoImg = document.querySelector('.logo img');
    if (logoImg) {
        logoImg.alt = CONFIG.BUSINESS_NAME;
    }
}

/* ===== TOAST NOTIFICATION SYSTEM ===== */
function initToastSystem() {
    window.showToast = function(message, type = 'info', duration = 5000) {
        // Remove existing toasts
        const existingToasts = document.querySelectorAll('.toast');
        existingToasts.forEach(toast => toast.remove());
        
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `
            <div class="toast-content">
                <strong>${type.charAt(0).toUpperCase() + type.slice(1)}:</strong>
                <span>${message}</span>
            </div>
            <button class="toast-close" aria-label="Close">✕</button>
        `;
        
        // Add styles
        toast.style.position = 'fixed';
        toast.style.bottom = '20px';
        toast.style.right = '20px';
        toast.style.padding = 'var(--spacing-md)';
        toast.style.borderRadius = 'var(--border-radius)';
        toast.style.boxShadow = 'var(--shadow-lg)';
        toast.style.zIndex = '1001';
        toast.style.maxWidth = '350px';
        toast.style.animation = 'slideIn 0.3s ease';
        
        if (type === 'success') {
            toast.style.backgroundColor = '#4CAF50';
            toast.style.color = 'white';
        } else if (type === 'error') {
            toast.style.backgroundColor = '#f44336';
            toast.style.color = 'white';
        } else if (type === 'warning') {
            toast.style.backgroundColor = '#ff9800';
            toast.style.color = 'white';
        } else {
            toast.style.backgroundColor = '#2196F3';
            toast.style.color = 'white';
        }
        
        // Add to document
        document.body.appendChild(toast);
        
        // Add close functionality
        const closeBtn = toast.querySelector('.toast-close');
        closeBtn.addEventListener('click', () => {
            toast.remove();
        });
        
        // Auto-remove after duration
        setTimeout(() => {
            if (toast.parentNode) {
                toast.remove();
            }
        }, duration);
        
        return toast;
    };
}

/* ===== WHATSAPP BUTTON ===== */
function initWhatsAppButton() {
    const whatsappBtn = document.querySelector('.whatsapp-button');
    if (whatsappBtn) {
        const phone = CONFIG.WHATSAPP_PHONE || CONFIG.CONTACT_PHONE.replace(/[^\d+]/g, '');
        const message = `Hello ${CONFIG.BUSINESS_NAME}, I'm interested in your gobar feedstock services.`;
        const whatsappUrl = `https://wa.me/${phone}?text=${encodeURIComponent(message)}`;
        
        whatsappBtn.href = whatsappUrl;
        whatsappBtn.target = '_blank';
        whatsappBtn.rel = 'noopener noreferrer';
        
        // Add click event for analytics
        whatsappBtn.addEventListener('click', function() {
            console.log('WhatsApp contact initiated');
        });
    }
}

/* ===== TOOLTIPS ===== */
function initTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function(e) {
            const tooltipText = this.getAttribute('data-tooltip');
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = tooltipText;
            
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.position = 'fixed';
            tooltip.style.left = rect.left + rect.width / 2 - tooltip.offsetWidth / 2 + 'px';
            tooltip.style.top = rect.top - tooltip.offsetHeight - 5 + 'px';
            tooltip.style.zIndex = '10000';
            tooltip.style.backgroundColor = 'var(--color-text)';
            tooltip.style.color = 'white';
            tooltip.style.padding = '0.5rem 0.75rem';
            tooltip.style.borderRadius = '4px';
            tooltip.style.fontSize = '0.875rem';
            tooltip.style.whiteSpace = 'nowrap';
            
            this._tooltip = tooltip;
        });
        
        element.addEventListener('mouseleave', function() {
            if (this._tooltip) {
                this._tooltip.remove();
                this._tooltip = null;
            }
        });
    });
}

/* ===== LAZY LOADING ===== */
function initLazyLoading() {
    if ('IntersectionObserver' in window) {
        const lazyImages = document.querySelectorAll('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    observer.unobserve(img);
                }
            });
        });
        
        lazyImages.forEach(img => imageObserver.observe(img));
    } else {
        // Fallback for older browsers
        const lazyImages = document.querySelectorAll('img[data-src]');
        lazyImages.forEach(img => {
            img.src = img.dataset.src;
        });
    }
}

/* ===== FORM VALIDATIONS ===== */
function initFormValidations() {
    // Add input mask for phone numbers
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            let value = e.target.value.replace(/\D/g, '');
            
            if (value.length > 10) {
                value = value.substring(0, 10);
            }
            
            if (value.length > 6) {
                value = value.substring(0, 6) + '-' + value.substring(6);
            }
            if (value.length > 3) {
                value = value.substring(0, 3) + '-' + value.substring(3);
            }
            
            e.target.value = value;
        });
    });
    
    // Add validation for number inputs
    const numberInputs = document.querySelectorAll('input[type="number"]');
    numberInputs.forEach(input => {
        input.addEventListener('input', function(e) {
            const min = parseFloat(this.min) || 0;
            const max = parseFloat(this.max) || Infinity;
            let value = parseFloat(this.value) || 0;
            
            if (value < min) value = min;
            if (value > max) value = max;
            
            this.value = value;
        });
    });
    
    // Add date validation
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        const today = new Date().toISOString().split('T')[0];
        if (!input.min) {
            input.min = today;
        }
    });
}

/* ===== USER STATUS MANAGEMENT ===== */
function updateUserStatus() {
    const isLoggedIn = API.isAuthenticated();
    const userType = API.getUserType();
    const userName = API.getUserName();
    
    // Update elements that show user status
    const userElements = document.querySelectorAll('.user-status, .user-name');
    userElements.forEach(el => {
        if (isLoggedIn && userName) {
            el.textContent = userName;
        } else {
            el.textContent = 'Guest';
        }
    });
    
    // Update login/logout buttons
    const logoutButtons = document.querySelectorAll('.logout-btn');
    logoutButtons.forEach(btn => {
        btn.style.display = isLoggedIn ? 'inline-block' : 'none';
    });
    
    const loginButtons = document.querySelectorAll('.login-btn');
    loginButtons.forEach(btn => {
        btn.style.display = isLoggedIn ? 'none' : 'inline-block';
    });
}

/* ===== ONLINE/OFFLINE STATUS ===== */
function updateOnlineStatus() {
    const isOnline = navigator.onLine;
    const statusElement = document.getElementById('online-status');
    
    if (statusElement) {
        statusElement.textContent = isOnline ? 'Online' : 'Offline';
        statusElement.className = isOnline ? 'online' : 'offline';
        
        // Add CSS classes for styling
        if (isOnline) {
            statusElement.style.color = '#4CAF50';
            statusElement.style.fontWeight = '600';
        } else {
            statusElement.style.color = '#f44336';
            statusElement.style.fontWeight = '600';
        }
    }
    
    // Show notification on status change
    if (window._wasOnline !== undefined && window._wasOnline !== isOnline) {
        const message = isOnline ? 
            'You are back online. Pending submissions will be sent.' :
            'You are offline. Submissions will be saved locally.';
        
        showToast(message, isOnline ? 'success' : 'warning');
    }
    
    window._wasOnline = isOnline;
}

/* ===== FORM VALIDATION HELPERS ===== */
function validatePhone(phone) {
    const phoneRegex = /^[6-9]\d{9}$/;
    const cleaned = phone.replace(/[^\d]/g, '');
    return phoneRegex.test(cleaned);
}

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validateRequired(field) {
    return field && field.trim().length > 0;
}

function validateNumber(value, min = 0, max = 1000000) {
    const num = Number(value);
    return !isNaN(num) && num >= min && num <= max;
}

function validatePassword(password) {
    // At least 8 characters, one uppercase, one lowercase, one number
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$/;
    return passwordRegex.test(password);
}

/* ===== LOADING STATE MANAGEMENT ===== */
function setLoading(button, isLoading) {
    if (isLoading) {
        button.disabled = true;
        button.dataset.originalText = button.textContent;
        button.innerHTML = '<span class="loading"></span> Processing...';
        button.style.opacity = '0.7';
    } else {
        button.disabled = false;
        if (button.dataset.originalText) {
            button.textContent = button.dataset.originalText;
        }
        button.style.opacity = '1';
    }
}

/* ===== FORM FIELD ERROR HELPERS ===== */
function showFieldError(field, message) {
    clearFieldError(field);
    
    field.classList.add('error');
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'field-error';
    errorDiv.textContent = message;
    errorDiv.style.color = '#f44336';
    errorDiv.style.fontSize = '0.875rem';
    errorDiv.style.marginTop = '0.25rem';
    
    field.parentNode.appendChild(errorDiv);
}

function clearFieldError(field) {
    field.classList.remove('error');
    
    const existingError = field.parentNode.querySelector('.field-error');
    if (existingError) {
        existingError.remove();
    }
}

/* ===== LOGOUT FUNCTION ===== */
function logout() {
    if (confirm('Are you sure you want to logout?')) {
        API.logout();
        showToast('Logged out successfully', 'success');
        
        // Update navigation and redirect
        setTimeout(() => {
            updateNavigation();
            window.location.href = 'index.html';
        }, 1000);
    }
}

/* ===== VIEW ORDERS FUNCTION ===== */
function viewOrders() {
    if (API.getUserType() === 'buyer') {
        window.location.href = 'buyer-dashboard.html#orders';
    } else {
        showToast('Please login as a buyer to view orders', 'warning');
    }
}

/* ===== EXPORT FUNCTIONS ===== */
window.validatePhone = validatePhone;
window.validateEmail = validateEmail;
window.validateRequired = validateRequired;
window.validateNumber = validateNumber;
window.validatePassword = validatePassword;
window.setLoading = setLoading;
window.showFieldError = showFieldError;
window.clearFieldError = clearFieldError;
window.logout = logout;
window.viewOrders = viewOrders;