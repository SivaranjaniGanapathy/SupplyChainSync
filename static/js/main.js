// Main JS file for inventory management system

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    const popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Get notification count periodically
    function updateNotificationCount() {
        fetch('/api/notifications/count')
            .then(response => response.json())
            .then(data => {
                const notificationCount = document.getElementById('notification-count');
                if (notificationCount) {
                    notificationCount.textContent = data.count;
                    if (data.count > 0) {
                        notificationCount.style.display = 'flex';
                    } else {
                        notificationCount.style.display = 'none';
                    }
                }
            })
            .catch(error => console.error('Error fetching notification count:', error));
    }

    // Mark notification as read
    const markAsReadButtons = document.querySelectorAll('.mark-notification-read');
    markAsReadButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const notificationId = this.getAttribute('data-notification-id');
            
            fetch(`/notifications/mark_read/${notificationId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const notificationItem = this.closest('.notification-item');
                    notificationItem.classList.remove('bg-light');
                    this.style.display = 'none';
                    updateNotificationCount();
                }
            })
            .catch(error => console.error('Error marking notification as read:', error));
        });
    });

    // Update stock level indicators
    const stockLevelIndicators = document.querySelectorAll('.stock-level-indicator');
    stockLevelIndicators.forEach(indicator => {
        const quantity = parseInt(indicator.getAttribute('data-quantity'));
        const minLevel = parseInt(indicator.getAttribute('data-min-level'));
        const maxLevel = parseInt(indicator.getAttribute('data-max-level') || (minLevel * 3));
        
        const levelEl = indicator.querySelector('.level');
        const percentage = Math.min((quantity / maxLevel) * 100, 100);
        
        levelEl.style.width = `${percentage}%`;
        
        if (quantity <= 0) {
            levelEl.classList.add('level-danger');
        } else if (quantity < minLevel) {
            levelEl.classList.add('level-warning');
        } else {
            levelEl.classList.add('level-good');
        }
    });

    // Check inventory availability when adding to order
    const quantityInput = document.getElementById('quantity');
    const productSelect = document.getElementById('product_id');
    
    if (quantityInput && productSelect) {
        function checkInventory() {
            const productId = productSelect.value;
            const quantity = quantityInput.value;
            
            if (productId && quantity > 0) {
                fetch(`/api/check_inventory/${productId}/${quantity}`)
                    .then(response => response.json())
                    .then(data => {
                        const stockInfoElement = document.getElementById('stock-info');
                        if (stockInfoElement) {
                            if (data.available) {
                                stockInfoElement.textContent = `Stock available (${data.current_stock} units)`;
                                stockInfoElement.className = 'text-success';
                            } else {
                                stockInfoElement.textContent = `Insufficient stock (${data.current_stock} units available)`;
                                stockInfoElement.className = 'text-danger';
                            }
                        }
                    })
                    .catch(error => console.error('Error checking inventory:', error));
            }
        }
        
        productSelect.addEventListener('change', checkInventory);
        quantityInput.addEventListener('input', checkInventory);
    }

    // Initialize notification count
    updateNotificationCount();
    
    // Update notification count every 60 seconds
    setInterval(updateNotificationCount, 60000);
});
