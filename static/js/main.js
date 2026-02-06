document.addEventListener('DOMContentLoaded', function() {
  // Initialize all components
  initNavigation();
  initProductQuantity();
  initFormValidation();
  initPaymentMethods();
  initImageGallery();
});

// Mobile navigation toggle
function initNavigation() {
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const mobileMenu = document.getElementById('mobile-menu');
  
  if (mobileMenuBtn && mobileMenu) {
    mobileMenuBtn.addEventListener('click', function() {
      mobileMenu.classList.toggle('hidden');
    });
  }
}

// Product quantity controls
function initProductQuantity() {
  const incrementBtns = document.querySelectorAll('.increment-btn');
  const decrementBtns = document.querySelectorAll('.decrement-btn');
  
  incrementBtns.forEach(btn => {
    btn.addEventListener('click', function() {
      const inputId = this.dataset.target;
      const input = document.getElementById(inputId);
      if (input) {
        input.value = parseInt(input.value) + 1;
        updateSubtotal(inputId);
      }
    });
  });
  
  decrementBtns.forEach(btn => {
    btn.addEventListener('click', function() {
      const inputId = this.dataset.target;
      const input = document.getElementById(inputId);
      if (input && parseInt(input.value) > 1) {
        input.value = parseInt(input.value) - 1;
        updateSubtotal(inputId);
      }
    });
  });
}

// Update product subtotal when quantity changes
function updateSubtotal(inputId) {
  const quantityInput = document.getElementById(inputId);
  const subtotalElement = document.getElementById(`subtotal-${inputId.replace('quantity-', '')}`);
  const priceElement = document.getElementById(`price-${inputId.replace('quantity-', '')}`);
  
  if (quantityInput && subtotalElement && priceElement) {
    const price = parseFloat(priceElement.dataset.price);
    const quantity = parseInt(quantityInput.value);
    const subtotal = price * quantity;
    
    subtotalElement.textContent = `GH₵ ${subtotal.toFixed(2)}`;
  }
}

// Form validation
function initFormValidation() {
  const forms = document.querySelectorAll('form[data-validate="true"]');
  
  forms.forEach(form => {
    form.addEventListener('submit', function(e) {
      let isValid = true;
      
      // Check required fields
      const requiredFields = form.querySelectorAll('[required]');
      requiredFields.forEach(field => {
        if (!field.value.trim()) {
          isValid = false;
          showError(field, 'This field is required');
        } else {
          clearError(field);
        }
      });
      
      // Email validation
      const emailFields = form.querySelectorAll('input[type="email"]');
      emailFields.forEach(field => {
        if (field.value && !isValidEmail(field.value)) {
          isValid = false;
          showError(field, 'Please enter a valid email address');
        }
      });
      
      // Phone validation for Ghana numbers
      const phoneFields = form.querySelectorAll('input[type="tel"]');
      phoneFields.forEach(field => {
        if (field.value && !isValidGhanaPhone(field.value)) {
          isValid = false;
          showError(field, 'Please enter a valid Ghana phone number');
        }
      });
      
      if (!isValid) {
        e.preventDefault();
      }
    });
  });
}

function showError(field, message) {
  // Clear any existing error
  clearError(field);
  
  // Add error class to input
  field.classList.add('border-red-500');
  
  // Create and append error message
  const errorMessage = document.createElement('p');
  errorMessage.className = 'text-red-500 text-sm mt-1';
  errorMessage.textContent = message;
  
  field.parentNode.appendChild(errorMessage);
}

function clearError(field) {
  field.classList.remove('border-red-500');
  
  // Remove any existing error messages
  const errorMessage = field.parentNode.querySelector('.text-red-500');
  if (errorMessage) {
    errorMessage.remove();
  }
}

function isValidEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}

function isValidGhanaPhone(phone) {
  // Ghana phone format validation
  // Accepts: +233xxxxxxxxx, 233xxxxxxxxx, 0xxxxxxxxx
  const re = /^(\+233|233|0)[2-9][0-9]{8}$/;
  return re.test(phone);
}

// Payment method toggling
function initPaymentMethods() {
  const paymentMethods = document.querySelectorAll('input[name="payment_method"]');
  const momoDetails = document.getElementById('mobile-money-details');
  const cardDetails = document.getElementById('card-payment-details');
  const podDetails = document.getElementById('pay-on-delivery-details');
  
  if (paymentMethods.length && momoDetails && cardDetails && podDetails) {
    paymentMethods.forEach(method => {
      method.addEventListener('change', function() {
        // Hide all payment details sections
        momoDetails.classList.add('hidden');
        cardDetails.classList.add('hidden');
        podDetails.classList.add('hidden');
        
        // Show selected payment method details
        if (this.value === 'mobile_money') {
          momoDetails.classList.remove('hidden');
        } else if (this.value === 'card') {
          cardDetails.classList.remove('hidden');
        } else if (this.value === 'pay_on_delivery') {
          podDetails.classList.remove('hidden');
        }
      });
    });
  }
}

// Product image gallery
function initImageGallery() {
  const mainImage = document.getElementById('main-product-image');
  const thumbnails = document.querySelectorAll('.product-thumbnail');
  
  if (mainImage && thumbnails.length) {
    thumbnails.forEach(thumb => {
      thumb.addEventListener('click', function() {
        // Update main image
        mainImage.src = this.dataset.image;
        
        // Update active thumbnail
        thumbnails.forEach(t => t.classList.remove('border-secondary'));
        this.classList.add('border-secondary');
      });
    });
  }
}

// Mobile Money API integration placeholder
function processMomoPayment(provider, number, amount) {
  console.log(`Processing ${provider} payment for ${number} of amount GH₵${amount}`);
  // In a real application, this would make an API call to the payment provider
  
  return new Promise((resolve, reject) => {
    // Simulate API call
    setTimeout(() => {
      if (Math.random() > 0.2) { // 80% success rate for testing
        resolve({
          success: true,
          transaction_id: 'MOMO' + Math.floor(Math.random() * 1000000000),
          message: 'Payment successful'
        });
      } else {
        reject({
          success: false,
          error_code: 'PAYMENT_FAILED',
          message: 'Payment could not be processed. Please try again.'
        });
      }
    }, 2000);
  });
}

// Credit card payment processing placeholder
function processCardPayment(cardDetails, amount) {
  console.log(`Processing card payment of amount GH₵${amount}`);
  // In a real application, this would integrate with a secure payment gateway
  
  return new Promise((resolve, reject) => {
    // Simulate API call
    setTimeout(() => {
      if (Math.random() > 0.2) { // 80% success rate for testing
        resolve({
          success: true,
          transaction_id: 'CARD' + Math.floor(Math.random() * 1000000000),
          message: 'Payment successful'
        });
      } else {
        reject({
          success: false,
          error_code: 'CARD_DECLINED',
          message: 'Card was declined. Please try another payment method.'
        });
      }
    }, 2000);
  });
}