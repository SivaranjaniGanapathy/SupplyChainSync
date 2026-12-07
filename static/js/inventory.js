// Inventory management specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Update inventory table styling
    const inventoryTable = document.getElementById('inventory-table');
    if (inventoryTable) {
        const rows = inventoryTable.querySelectorAll('tbody tr');
        
        rows.forEach(row => {
            const quantityCell = row.querySelector('.quantity-cell');
            const minLevelCell = row.querySelector('.min-level-cell');
            
            if (quantityCell && minLevelCell) {
                const quantity = parseInt(quantityCell.textContent);
                const minLevel = parseInt(minLevelCell.textContent);
                
                if (quantity <= 0) {
                    row.classList.add('out-of-stock');
                } else if (quantity < minLevel) {
                    row.classList.add('low-stock');
                }
            }
        });
    }
    
    // Add inventory form validation
    const inventoryForm = document.getElementById('inventory-form');
    if (inventoryForm) {
        inventoryForm.addEventListener('submit', function(e) {
            const quantityInput = document.getElementById('quantity');
            const minStockInput = document.getElementById('min_stock_level');
            
            const quantity = parseInt(quantityInput.value);
            const minStock = parseInt(minStockInput.value);
            
            let isValid = true;
            
            if (isNaN(quantity) || quantity < 0) {
                setInputError(quantityInput, 'Quantity must be a positive number');
                isValid = false;
            } else {
                clearInputError(quantityInput);
            }
            
            if (isNaN(minStock) || minStock < 1) {
                setInputError(minStockInput, 'Minimum stock level must be at least 1');
                isValid = false;
            } else {
                clearInputError(minStockInput);
            }
            
            if (!isValid) {
                e.preventDefault();
            }
        });
    }
    
    // Filter inventory table
    const inventoryFilter = document.getElementById('inventory-filter');
    if (inventoryFilter) {
        inventoryFilter.addEventListener('input', function() {
            const filterText = this.value.toLowerCase();
            const rows = document.querySelectorAll('#inventory-table tbody tr');
            
            rows.forEach(row => {
                const productName = row.querySelector('.product-name').textContent.toLowerCase();
                const sku = row.querySelector('.sku').textContent.toLowerCase();
                
                if (productName.includes(filterText) || sku.includes(filterText)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
    
    // Sort inventory table
    const sortableHeaders = document.querySelectorAll('#inventory-table th.sortable');
    sortableHeaders.forEach(header => {
        header.addEventListener('click', function() {
            const table = document.getElementById('inventory-table');
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            
            // Get the column index to sort by
            const index = Array.from(header.parentNode.children).indexOf(header);
            
            // Get the current sort direction or default to ascending
            const direction = header.getAttribute('data-sort-direction') === 'asc' ? 'desc' : 'asc';
            
            // Update all headers to show they're not sorted
            sortableHeaders.forEach(h => {
                h.removeAttribute('data-sort-direction');
                h.querySelector('svg.sort-icon')?.remove();
            });
            
            // Update this header to show it's sorted
            header.setAttribute('data-sort-direction', direction);
            
            // Add the appropriate sort icon
            const sortIcon = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            sortIcon.setAttribute('class', 'sort-icon ms-1');
            sortIcon.setAttribute('width', '12');
            sortIcon.setAttribute('height', '12');
            sortIcon.setAttribute('viewBox', '0 0 16 16');
            
            const iconPath = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            if (direction === 'asc') {
                iconPath.setAttribute('d', 'M8 4a.5.5 0 0 1 .5.5v5.793l2.146-2.147a.5.5 0 0 1 .708.708l-3 3a.5.5 0 0 1-.708 0l-3-3a.5.5 0 1 1 .708-.708L7.5 10.293V4.5A.5.5 0 0 1 8 4z');
            } else {
                iconPath.setAttribute('d', 'M8 12a.5.5 0 0 0 .5-.5v-5.793l2.146 2.147a.5.5 0 0 0 .708-.708l-3-3a.5.5 0 0 0-.708 0l-3 3a.5.5 0 1 0 .708.708L7.5 5.707V11.5a.5.5 0 0 0 .5.5z');
            }
            
            sortIcon.appendChild(iconPath);
            header.appendChild(sortIcon);
            
            // Sort the rows
            rows.sort((a, b) => {
                let aValue = a.cells[index].textContent.trim();
                let bValue = b.cells[index].textContent.trim();
                
                // If values are numbers, convert them for numeric sorting
                if (!isNaN(aValue) && !isNaN(bValue)) {
                    aValue = parseFloat(aValue);
                    bValue = parseFloat(bValue);
                }
                
                if (direction === 'asc') {
                    if (aValue < bValue) return -1;
                    if (aValue > bValue) return 1;
                    return 0;
                } else {
                    if (aValue < bValue) return 1;
                    if (aValue > bValue) return -1;
                    return 0;
                }
            });
            
            // Reattach the sorted rows
            rows.forEach(row => tbody.appendChild(row));
        });
    });
    
    // Helper functions for form validation
    function setInputError(input, message) {
        const formControl = input.parentElement;
        const errorElement = formControl.querySelector('.invalid-feedback') || document.createElement('div');
        errorElement.className = 'invalid-feedback';
        errorElement.textContent = message;
        
        input.classList.add('is-invalid');
        if (!formControl.querySelector('.invalid-feedback')) {
            formControl.appendChild(errorElement);
        }
    }
    
    function clearInputError(input) {
        input.classList.remove('is-invalid');
    }
});
