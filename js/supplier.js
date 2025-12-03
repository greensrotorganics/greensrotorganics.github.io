/* ===== SUPPLIER FORM HANDLING - MIDDLEMAN MODEL ===== */
document.addEventListener('DOMContentLoaded', function() {
    const supplierForm = document.getElementById('supplier-form');
    
    if (supplierForm) {
        initSupplierForm();
    }
});

function initSupplierForm() {
    const form = document.getElementById('supplier-form');
    const submitBtn = form.querySelector('.submit-btn');
    
    // Form validation
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        if (!validateSupplierForm()) {
            return;
        }
        
        // Get form data
        const formData = {
            name: document.getElementById('name').value.trim(),
            phone: document.getElementById('phone').value.trim(),
            location: document.getElementById('location').value.trim(),
            daily_capacity_kg: document.getElementById('daily_capacity_kg').value,
            transport: document.getElementById('transport').checked,
            remarks: document.getElementById('remarks').value.trim()
        };
        
        // Set loading state
        setLoading(submitBtn, true);
        
        try {
            // Submit to API - This is for supplier registration, not submission
            // For actual submission, sellers need to login and use new-submission.html
            const response = await API.contactUs({
                ...formData,
                type: 'supplier_registration',
                subject: 'New Supplier Registration'
            });
            
            // Show success message
            showToast('Registration submitted successfully! We will contact you soon.', 'success');
            
            // Reset form
            form.reset();
            
            // Redirect to thank you page after delay
            setTimeout(() => {
                window.location.href = 'thankyou.html?type=supplier';
            }, 1500);
            
        } catch (error) {
            showToast(error.message || 'Failed to submit registration. Please try again.', 'error');
            console.error('Supplier registration error:', error);
        } finally {
            setLoading(submitBtn, false);
        }
    });
    
    // Real-time validation
    const inputs = form.querySelectorAll('input, textarea');
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateField(this);
        });
        
        input.addEventListener('input', function() {
            clearFieldError(this);
        });
    });
    
    // Phone number formatting
    const phoneInput = document.getElementById('phone');
    if (phoneInput) {
        phoneInput.addEventListener('input', function(e) {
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
    }
    
    // Capacity input validation
    const capacityInput = document.getElementById('daily_capacity_kg');
    if (capacityInput) {
        capacityInput.addEventListener('input', function() {
            let value = this.value.replace(/\D/g, '');
            
            if (value > 100000) {
                value = 100000;
            }
            
            this.value = value;
            
            // Update capacity display
            const capacityDisplay = document.getElementById('capacity-display');
            if (capacityDisplay && value) {
                const tons = Math.round(value / 1000);
                capacityDisplay.textContent = `≈ ${tons} metric tons per day`;
                capacityDisplay.style.display = 'block';
                
                // Update earnings estimate
                updateEarningsEstimate(value);
            }
        });
    }
}

function validateSupplierForm() {
    const requiredFields = [
        { id: 'name', name: 'Full Name' },
        { id: 'phone', name: 'Phone Number' },
        { id: 'location', name: 'Village/Town' },
        { id: 'daily_capacity_kg', name: 'Daily Capacity' }
    ];
    
    let isValid = true;
    
    // Check required fields
    requiredFields.forEach(field => {
        const element = document.getElementById(field.id);
        const value = element ? element.value.trim() : '';
        
        if (!validateRequired(value)) {
            showFieldError(element, `${field.name} is required`);
            isValid = false;
        }
    });
    
    // Validate phone
    const phone = document.getElementById('phone').value.trim();
    if (validateRequired(phone)) {
        const phoneRegex = /^[6-9]\d{2}-\d{3}-\d{4}$/;
        if (!phoneRegex.test(phone)) {
            showFieldError(document.getElementById('phone'), 'Please enter a valid Indian phone number');
            isValid = false;
        }
    }
    
    // Validate capacity
    const capacity = document.getElementById('daily_capacity_kg').value;
    if (!validateNumber(capacity, 1, 100000)) {
        showFieldError(document.getElementById('daily_capacity_kg'), 
            'Please enter a valid capacity between 1 and 100,000 kg');
        isValid = false;
    }
    
    return isValid;
}

function validateField(field) {
    const value = field.value.trim();
    const fieldId = field.id;
    
    switch (fieldId) {
        case 'name':
            if (!validateRequired(value)) {
                showFieldError(field, 'Name is required');
                return false;
            }
            break;
            
        case 'phone':
            if (!validateRequired(value)) {
                showFieldError(field, 'Phone number is required');
                return false;
            }
            const phoneRegex = /^[6-9]\d{2}-\d{3}-\d{4}$/;
            if (!phoneRegex.test(value)) {
                showFieldError(field, 'Please enter a valid Indian phone number');
                return false;
            }
            break;
            
        case 'location':
            if (!validateRequired(value)) {
                showFieldError(field, 'Location is required');
                return false;
            }
            break;
            
        case 'daily_capacity_kg':
            if (!validateRequired(value)) {
                showFieldError(field, 'Daily capacity is required');
                return false;
            }
            if (!validateNumber(value, 1, 100000)) {
                showFieldError(field, 'Please enter a valid capacity between 1 and 100,000 kg');
                return false;
            }
            break;
    }
    
    clearFieldError(field);
    return true;
}

function updateEarningsEstimate(capacityKg) {
    const capacity = parseInt(capacityKg) || 0;
    if (capacity > 0) {
        const earnings = calculateEarnings(capacity);
        const earningsDisplay = document.getElementById('earnings-display');
        if (earningsDisplay) {
            earningsDisplay.innerHTML = `
                <div class="earnings-card" style="background: #E8F5E9; padding: var(--spacing-md); border-radius: var(--border-radius);">
                    <h4 style="color: var(--color-primary-dark); margin-bottom: var(--spacing-sm);">Estimated Monthly Earnings</h4>
                    <div class="earnings-grid" style="display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--spacing-sm); margin-bottom: var(--spacing-sm);">
                        <div class="earnings-item" style="text-align: center;">
                            <div class="earnings-value" style="font-size: 1.5rem; font-weight: 700; color: var(--color-primary);">₹${earnings.daily}</div>
                            <div class="earnings-label" style="font-size: 0.875rem; color: var(--color-text-light);">Daily</div>
                        </div>
                        <div class="earnings-item" style="text-align: center;">
                            <div class="earnings-value" style="font-size: 1.5rem; font-weight: 700; color: var(--color-primary);">₹${earnings.monthly}</div>
                            <div class="earnings-label" style="font-size: 0.875rem; color: var(--color-text-light);">Monthly</div>
                        </div>
                        <div class="earnings-item" style="text-align: center;">
                            <div class="earnings-value" style="font-size: 1.5rem; font-weight: 700; color: var(--color-primary);">₹${earnings.yearly}</div>
                            <div class="earnings-label" style="font-size: 0.875rem; color: var(--color-text-light);">Yearly</div>
                        </div>
                    </div>
                    <p class="earnings-note" style="font-size: 0.75rem; color: var(--color-text-light); text-align: center;">
                        *Based on estimated market rate of ₹2 per kg, 25 working days per month
                    </p>
                </div>
            `;
            earningsDisplay.style.display = 'block';
        }
    }
}

function calculateEarnings(capacityKg) {
    const pricePerKg = 2; // Example price: ₹2 per kg
    const workingDays = 25; // Assuming 25 working days per month
    
    const daily = capacityKg * pricePerKg;
    const monthly = daily * workingDays;
    const yearly = monthly * 12;
    
    return {
        daily: Math.round(daily).toLocaleString('en-IN'),
        monthly: Math.round(monthly).toLocaleString('en-IN'),
        yearly: Math.round(yearly).toLocaleString('en-IN')
    };
}