// Client-side form validation enhancements

document.addEventListener('DOMContentLoaded', function() {
    // Get all forms
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        // Add custom validation for number inputs
        const numberInputs = form.querySelectorAll('input[type="number"]');
        numberInputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateNumberInput(this);
            });
            
            input.addEventListener('input', function() {
                // Clear custom validity on input
                if (this.validity.valid) {
                    this.setCustomValidity('');
                }
            });
        });
        
        // Add custom validation for URL inputs
        const urlInputs = form.querySelectorAll('input[type="url"]');
        urlInputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateUrlInput(this);
            });
        });
        
        // Add custom validation for pattern inputs (names)
        const patternInputs = form.querySelectorAll('input[pattern]');
        patternInputs.forEach(input => {
            input.addEventListener('input', function() {
                validatePatternInput(this);
            });
        });
        
        // Form submission validation
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                
                // Focus on first invalid field
                const firstInvalid = form.querySelector(':invalid');
                if (firstInvalid) {
                    firstInvalid.focus();
                    firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
            form.classList.add('was-validated');
        });
    });
});

function validateNumberInput(input) {
    const value = parseInt(input.value);
    const min = parseInt(input.min);
    const max = parseInt(input.max);
    
    if (input.value && !isNaN(value)) {
        if (min !== undefined && value < min) {
            input.setCustomValidity(`Value must be at least ${min}.`);
            return false;
        }
        if (max !== undefined && value > max) {
            input.setCustomValidity(`Value must be at most ${max}.`);
            return false;
        }
    }
    
    input.setCustomValidity('');
    return true;
}

function validateUrlInput(input) {
    if (input.value && input.value.trim() !== '') {
        const urlPattern = /^https?:\/\/.+/;
        if (!urlPattern.test(input.value)) {
            input.setCustomValidity('URL must start with http:// or https://');
            return false;
        }
    }
    
    input.setCustomValidity('');
    return true;
}

function validatePatternInput(input) {
    const pattern = new RegExp(input.pattern);
    if (input.value && !pattern.test(input.value)) {
        // Use the title attribute as the error message if available
        const errorMsg = input.title || 'Invalid format.';
        input.setCustomValidity(errorMsg);
        return false;
    }
    
    input.setCustomValidity('');
    return true;
}

