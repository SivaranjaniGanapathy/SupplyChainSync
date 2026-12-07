// Orders management specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Order detail modal
    const orderDetailButtons = document.querySelectorAll('.view-order-details');
    orderDetailButtons.forEach(button => {
        button.addEventListener('click', function() {
            const orderId = this.getAttribute('data-order-id');
            const modalBody = document.querySelector('#orderDetailModal .modal-body');
            const modalTitle = document.querySelector('#orderDetailModal .modal-title');
            
            // Set modal to loading state
            modalBody.innerHTML = '<div class="text-center py-4"><div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div><p class="mt-2">Loading order details...</p></div>';
            modalTitle.textContent = 'Order Details';
            
            // Fetch order details
            fetch(`/orders/${orderId}`, {
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest' // Mark as AJAX request
                    }
                })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    return response.text();
                })
                .then(html => {
                    // Parse the order details HTML
                    const parser = new DOMParser();
                    const doc = parser.parseFromString(html, 'text/html');
                    const orderDetails = doc.querySelector('.order-details');
                    const orderTitle = doc.querySelector('h1');
                    
                    if (orderDetails) {
                        modalBody.innerHTML = '';
                        modalBody.appendChild(orderDetails.cloneNode(true));
                    } else {
                        modalBody.innerHTML = '<div class="alert alert-danger">Error loading order details.</div>';
                    }
                    
                    if (orderTitle) {
                        modalTitle.textContent = orderTitle.textContent;
                    } else {
                        // Use a default title based on the parsed content
                        const h2 = doc.querySelector('h2');
                        if (h2) {
                            modalTitle.textContent = h2.textContent;
                        }
                    }
                })
                .catch(error => {
                    console.error('Error fetching order details:', error);
                    modalBody.innerHTML = '<div class="alert alert-danger">Error loading order details. Please try again.</div>';
                });
        });
    });
    
    // Order status update handlers
    const processOrderButtons = document.querySelectorAll('.process-order');
    processOrderButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (confirm('Are you sure you want to process this order? This will update inventory levels.')) {
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = this.href;
                
                // Add CSRF token
                const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrf_token';
                csrfInput.value = csrfToken;
                form.appendChild(csrfInput);
                
                document.body.appendChild(form);
                form.submit();
            }
        });
    });
    
    const completeOrderButtons = document.querySelectorAll('.complete-order');
    completeOrderButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (confirm('Are you sure you want to mark this order as shipped?')) {
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = this.href;
                document.body.appendChild(form);
                form.submit();
            }
        });
    });
    
    const receiveOrderButtons = document.querySelectorAll('.receive-order');
    receiveOrderButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (confirm('Are you sure you want to mark this order as received? This will update your inventory.')) {
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = this.href;
                document.body.appendChild(form);
                form.submit();
            }
        });
    });
    
    // Supplier selection and form validation
    const orderForm = document.getElementById('order-form');
    const supplierCards = document.querySelectorAll('.supplier-card');
    const supplierRadios = document.querySelectorAll('.supplier-radio');
    const supplierIdField = document.getElementById('supplier_id');
    const submitButton = orderForm?.querySelector('button[type="submit"]');
    
    // Handle supplier card selection
    if (supplierCards.length > 0 && supplierIdField) {
        // Initialize select field with choices
        supplierIdField.innerHTML = '';
        supplierCards.forEach(card => {
            const supplierId = card.getAttribute('data-supplier-id');
            const option = document.createElement('option');
            option.value = supplierId;
            option.textContent = supplierId;
            supplierIdField.appendChild(option);
            
            // Make whole card clickable
            card.addEventListener('click', function(e) {
                if (!e.target.classList.contains('supplier-radio')) {
                    const radio = this.querySelector('.supplier-radio');
                    if (radio) {
                        radio.checked = true;
                        
                        // Manually trigger change event
                        const event = new Event('change');
                        radio.dispatchEvent(event);
                    }
                }
            });
        });
        
        // Set the selected supplier when radio button is clicked
        supplierRadios.forEach(radio => {
            radio.addEventListener('change', function() {
                const supplierId = this.value;
                supplierIdField.value = supplierId;
                
                // Highlight the selected card
                supplierCards.forEach(card => {
                    if (card.getAttribute('data-supplier-id') === supplierId) {
                        card.classList.add('border-primary');
                        
                        // Check if this supplier has inventory
                        const hasInventory = !card.querySelector('.text-warning');
                        
                        // Show warning if supplier has no inventory
                        if (!hasInventory && submitButton) {
                            // Add warning beneath the submit button
                            let warningEl = document.getElementById('supplier-warning');
                            if (!warningEl) {
                                warningEl = document.createElement('div');
                                warningEl.id = 'supplier-warning';
                                warningEl.className = 'alert alert-warning mt-2';
                                warningEl.innerHTML = '<i class="fas fa-exclamation-triangle me-1"></i> The selected supplier has no products available. You can still place an order, but you won\'t be able to add any items until they stock up.';
                                submitButton.parentNode.appendChild(warningEl);
                            }
                        } else {
                            // Remove warning if exists
                            const warningEl = document.getElementById('supplier-warning');
                            if (warningEl) {
                                warningEl.remove();
                            }
                        }
                    } else {
                        card.classList.remove('border-primary');
                    }
                });
            });
        });
        
        // Initially check first radio if none selected
        if (supplierRadios.length > 0 && !document.querySelector('.supplier-radio:checked')) {
            supplierRadios[0].checked = true;
            
            // Manually trigger change event
            const event = new Event('change');
            supplierRadios[0].dispatchEvent(event);
        }
    }
    
    // Order form validation
    if (orderForm) {
        orderForm.addEventListener('submit', function(e) {
            const checkedRadio = document.querySelector('.supplier-radio:checked');
            
            if (!checkedRadio) {
                e.preventDefault();
                alert('Please select a supplier.');
                return false;
            }
            
            // Ensure the supplier_id field is set with the selected value
            supplierIdField.value = checkedRadio.value;
            return true;
        });
    }
    
    // Order items form validation
    const orderItemForm = document.getElementById('order-item-form');
    if (orderItemForm) {
        orderItemForm.addEventListener('submit', function(e) {
            const productSelect = document.getElementById('product_id');
            const quantityInput = document.getElementById('quantity');
            const unitPriceInput = document.getElementById('unit_price');
            
            let isValid = true;
            
            if (!productSelect.value) {
                e.preventDefault();
                alert('Please select a product.');
                isValid = false;
            }
            
            const quantity = parseInt(quantityInput.value);
            if (isNaN(quantity) || quantity < 1) {
                e.preventDefault();
                alert('Please enter a valid quantity (minimum 1).');
                isValid = false;
            }
            
            const unitPrice = parseFloat(unitPriceInput.value);
            if (isNaN(unitPrice) || unitPrice <= 0) {
                e.preventDefault();
                alert('Please enter a valid unit price.');
                isValid = false;
            }
            
            return isValid;
        });
    }
    
    // Order status progression visualization
    function updateOrderStatusProgress() {
        const statusElements = document.querySelectorAll('.order-status-progress');
        statusElements.forEach(statusEl => {
            const currentStatus = statusEl.getAttribute('data-status');
            const statuses = ['pending', 'processing', 'shipped', 'delivered'];
            const currentIndex = statuses.indexOf(currentStatus.toLowerCase());
            
            const progressItems = statusEl.querySelectorAll('.order-status-item');
            progressItems.forEach((item, index) => {
                if (index < currentIndex) {
                    item.classList.add('completed');
                } else if (index === currentIndex) {
                    item.classList.add('active');
                }
            });
        });
    }
    
    // Filter orders tables
    // Incoming orders filter
    const incomingOrderFilter = document.getElementById('incoming-order-filter');
    if (incomingOrderFilter) {
        incomingOrderFilter.addEventListener('input', function() {
            const filterText = this.value.toLowerCase();
            const rows = document.querySelectorAll('#incoming-orders-table tbody tr');
            
            rows.forEach(row => {
                let text = '';
                // Get text content from all cells (except the last one which contains actions)
                for (let i = 0; i < row.cells.length - 1; i++) {
                    text += ' ' + row.cells[i].textContent.toLowerCase();
                }
                
                if (text.includes(filterText)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
    
    // Outgoing orders filter
    const outgoingOrderFilter = document.getElementById('outgoing-order-filter');
    if (outgoingOrderFilter) {
        outgoingOrderFilter.addEventListener('input', function() {
            const filterText = this.value.toLowerCase();
            const rows = document.querySelectorAll('#outgoing-orders-table tbody tr');
            
            rows.forEach(row => {
                let text = '';
                // Get text content from all cells (except the last one which contains actions)
                for (let i = 0; i < row.cells.length - 1; i++) {
                    text += ' ' + row.cells[i].textContent.toLowerCase();
                }
                
                if (text.includes(filterText)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
    
    // Legacy support for old filter
    const orderFilter = document.getElementById('order-filter');
    if (orderFilter) {
        orderFilter.addEventListener('input', function() {
            const filterText = this.value.toLowerCase();
            const rows = document.querySelectorAll('#orders-table tbody tr');
            
            rows.forEach(row => {
                const orderNumber = row.querySelector('.order-number')?.textContent.toLowerCase() || '';
                const customer = row.querySelector('.customer-name')?.textContent.toLowerCase() || '';
                const status = row.querySelector('.order-status')?.textContent.toLowerCase() || '';
                
                if (orderNumber.includes(filterText) || customer.includes(filterText) || status.includes(filterText)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
    
    // Initialize order status progress
    updateOrderStatusProgress();
});
