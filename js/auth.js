/* ===== AUTHENTICATION HANDLING ===== */
document.addEventListener('DOMContentLoaded', function() {
    initAuthPage();
});

function initAuthPage() {
    // Tab switching
    const tabs = document.querySelectorAll('.auth-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            switchTab(tabId);
        });
    });

    // User type selection
    const userTypeBtns = document.querySelectorAll('.user-type-btn');
    userTypeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const userType = this.dataset.type;
            selectUserType(userType);
        });
    });

    // Tab switching links
    const switchToRegister = document.querySelector('.switch-to-register');
    if (switchToRegister) {
        switchToRegister.addEventListener('click', function(e) {
            e.preventDefault();
            switchTab('register');
        });
    }

    const switchToLogin = document.querySelector('.switch-to-login');
    if (switchToLogin) {
        switchToLogin.addEventListener('click', function(e) {
            e.preventDefault();
            switchTab('login');
        });
    }

    // Form submissions
    const loginForm = document.getElementById('login-form-content');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    const registerForm = document.getElementById('register-form-content');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }

    // Check if user is already logged in
    checkExistingLogin();
}

function switchTab(tabId) {
    // Update tabs
    document.querySelectorAll('.auth-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tab === tabId);
    });

    // Update content
    document.querySelectorAll('.auth-content').forEach(content => {
        content.classList.toggle('active', content.id === `${tabId}-form`);
    });

    // Reset forms when switching
    if (tabId === 'register') {
        resetRegisterForm();
    } else {
        resetLoginForm();
    }
}

function selectUserType(userType) {
    const userTypeBtns = document.querySelectorAll('.user-type-btn');
    userTypeBtns.forEach(btn => {
        btn.classList.toggle('selected', btn.dataset.type === userType);
    });

    // Update hidden input
    document.getElementById('register-user-type').value = userType;

    // Show/hide specific fields
    const sellerFields = document.getElementById('seller-fields');
    const buyerFields = document.getElementById('buyer-fields');

    if (userType === 'seller') {
        if (sellerFields) sellerFields.classList.remove('hidden');
        if (buyerFields) buyerFields.classList.add('hidden');
    } else if (userType === 'buyer') {
        if (sellerFields) sellerFields.classList.add('hidden');
        if (buyerFields) buyerFields.classList.remove('hidden');
    }
}

async function handleLogin(e) {
    e.preventDefault();

    const email = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value;
    const submitBtn = e.target.querySelector('button[type="submit"]');

    // Validation
    if (!validateLoginForm(email, password)) {
        return;
    }

    setLoading(submitBtn, true);

    try {
        const response = await API.login({
            email,
            password
        });

        if (response.success) {
            showToast('Login successful! Redirecting...', 'success');

            // Redirect based on user type
            setTimeout(() => {
                const userType = response.data.user.user_type;
                if (userType === 'seller') {
                    window.location.href = 'seller-dashboard.html';
                } else if (userType === 'buyer') {
                    window.location.href = 'buyer-dashboard.html';
                } else {
                    window.location.href = 'index.html';
                }
            }, 1500);

        } else {
            throw new Error(response.error || 'Login failed');
        }

    } catch (error) {
        showToast(error.message || 'Invalid credentials. Please try again.', 'error');
        console.error('Login error:', error);
    } finally {
        setLoading(submitBtn, false);
    }
}

async function handleRegister(e) {
    e.preventDefault();

    const userType = document.getElementById('register-user-type').value;
    const fullName = document.getElementById('register-fullname').value.trim();
    const email = document.getElementById('register-email').value.trim();
    const phone = document.getElementById('register-phone').value.trim();
    const password = document.getElementById('register-password').value;
    const confirmPassword = document.getElementById('register-confirm-password').value;
    const submitBtn = e.target.querySelector('button[type="submit"]');

    // Validation
    if (!validateRegisterForm(userType, fullName, email, phone, password, confirmPassword)) {
        return;
    }

    setLoading(submitBtn, true);

    try {
        const registerData = {
            full_name: fullName,
            email: email,
            phone: phone,
            password: password,
            user_type: userType
        };

        // Add user-specific data
        if (userType === 'seller') {
            registerData.daily_capacity_kg = document.getElementById('seller-capacity').value;
            registerData.location = document.getElementById('seller-location').value;
        } else if (userType === 'buyer') {
            registerData.business_name = document.getElementById('buyer-business').value;
            registerData.business_address = document.getElementById('buyer-address').value;
        }

        const response = await API.register(registerData);

        if (response.success) {
            showToast('Registration successful! Please login to continue.', 'success');
            
            // Switch to login tab
            setTimeout(() => {
                switchTab('login');
                // Pre-fill login form
                document.getElementById('login-email').value = email;
            }, 1000);

        } else {
            throw new Error(response.error || 'Registration failed');
        }

    } catch (error) {
        showToast(error.message || 'Registration failed. Please try again.', 'error');
        console.error('Registration error:', error);
    } finally {
        setLoading(submitBtn, false);
    }
}

function validateLoginForm(email, password) {
    let isValid = true;

    if (!email) {
        showFieldError(document.getElementById('login-email'), 'Email or phone is required');
        isValid = false;
    }

    if (!password) {
        showFieldError(document.getElementById('login-password'), 'Password is required');
        isValid = false;
    } else if (password.length < 6) {
        showFieldError(document.getElementById('login-password'), 'Password must be at least 6 characters');
        isValid = false;
    }

    return isValid;
}

function validateRegisterForm(userType, fullName, email, phone, password, confirmPassword) {
    let isValid = true;

    // Check user type
    if (!userType) {
        showToast('Please select user type (Seller or Buyer)', 'error');
        isValid = false;
    }

    // Validate full name
    if (!fullName) {
        showFieldError(document.getElementById('register-fullname'), 'Full name is required');
        isValid = false;
    }

    // Validate email
    if (!email) {
        showFieldError(document.getElementById('register-email'), 'Email is required');
        isValid = false;
    } else if (!validateEmail(email)) {
        showFieldError(document.getElementById('register-email'), 'Please enter a valid email');
        isValid = false;
    }

    // Validate phone
    if (!phone) {
        showFieldError(document.getElementById('register-phone'), 'Phone number is required');
        isValid = false;
    } else if (!validatePhone(phone.replace(/[^\d]/g, ''))) {
        showFieldError(document.getElementById('register-phone'), 'Please enter a valid Indian phone number');
        isValid = false;
    }

    // Validate password
    if (!password) {
        showFieldError(document.getElementById('register-password'), 'Password is required');
        isValid = false;
    } else if (password.length < 8) {
        showFieldError(document.getElementById('register-password'), 'Password must be at least 8 characters');
        isValid = false;
    }

    // Validate confirm password
    if (password !== confirmPassword) {
        showFieldError(document.getElementById('register-confirm-password'), 'Passwords do not match');
        isValid = false;
    }

    // Validate terms
    const termsCheckbox = document.getElementById('register-terms');
    if (!termsCheckbox.checked) {
        showToast('Please accept the Terms & Conditions', 'error');
        isValid = false;
    }

    return isValid;
}

function resetLoginForm() {
    const form = document.getElementById('login-form-content');
    if (form) {
        form.reset();
        clearAllFieldErrors(form);
    }
}

function resetRegisterForm() {
    const form = document.getElementById('register-form-content');
    if (form) {
        form.reset();
        clearAllFieldErrors(form);
        
        // Reset user type selection
        document.querySelectorAll('.user-type-btn').forEach(btn => {
            btn.classList.remove('selected');
        });
        
        // Hide specific fields
        const sellerFields = document.getElementById('seller-fields');
        const buyerFields = document.getElementById('buyer-fields');
        if (sellerFields) sellerFields.classList.add('hidden');
        if (buyerFields) buyerFields.classList.add('hidden');
        document.getElementById('register-user-type').value = '';
    }
}

function checkExistingLogin() {
    const token = localStorage.getItem('auth_token');
    const userType = localStorage.getItem('user_type');
    
    if (token && userType) {
        // User is already logged in, redirect to appropriate dashboard
        if (userType === 'seller') {
            window.location.href = 'seller-dashboard.html';
        } else if (userType === 'buyer') {
            window.location.href = 'buyer-dashboard.html';
        }
    }
}

function clearAllFieldErrors(form) {
    const inputs = form.querySelectorAll('input, textarea, select');
    inputs.forEach(input => {
        clearFieldError(input);
    });
}

// Export functions
window.logout = logout;