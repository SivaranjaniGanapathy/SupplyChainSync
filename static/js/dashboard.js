// Dashboard specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Create charts for dashboard analytics
    createInventoryChart();
    createOrderStatusChart();
    
    // Function to create inventory chart
    function createInventoryChart() {
        const inventoryChartElement = document.getElementById('inventoryChart');
        if (!inventoryChartElement) return;
        
        // Get data attributes from the chart element
        const productNames = JSON.parse(inventoryChartElement.getAttribute('data-product-names'));
        const quantities = JSON.parse(inventoryChartElement.getAttribute('data-quantities'));
        const minLevels = JSON.parse(inventoryChartElement.getAttribute('data-min-levels'));
        
        const ctx = inventoryChartElement.getContext('2d');
        
        // Create the chart
        const inventoryChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: productNames,
                datasets: [
                    {
                        label: 'Current Stock',
                        data: quantities,
                        backgroundColor: 'rgba(54, 162, 235, 0.7)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1
                    },
                    {
                        label: 'Minimum Stock Level',
                        data: minLevels,
                        backgroundColor: 'rgba(255, 99, 132, 0.7)',
                        borderColor: 'rgba(255, 99, 132, 1)',
                        borderWidth: 1
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(255, 255, 255, 0.1)'
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                },
                plugins: {
                    legend: {
                        position: 'top',
                        labels: {
                            color: 'rgba(255, 255, 255, 0.7)'
                        }
                    },
                    title: {
                        display: true,
                        text: 'Inventory Status',
                        color: 'rgba(255, 255, 255, 0.9)',
                        font: {
                            size: 16
                        }
                    }
                }
            }
        });
    }
    
    // Function to create order status chart
    function createOrderStatusChart() {
        const orderChartElement = document.getElementById('orderStatusChart');
        if (!orderChartElement) return;
        
        // Get data attributes from the chart element
        const statuses = JSON.parse(orderChartElement.getAttribute('data-statuses'));
        const counts = JSON.parse(orderChartElement.getAttribute('data-counts'));
        
        const ctx = orderChartElement.getContext('2d');
        
        // Define colors for different statuses
        const statusColors = {
            'pending': 'rgba(255, 193, 7, 0.8)',
            'processing': 'rgba(23, 162, 184, 0.8)',
            'shipped': 'rgba(13, 110, 253, 0.8)',
            'delivered': 'rgba(40, 167, 69, 0.8)',
            'cancelled': 'rgba(220, 53, 69, 0.8)'
        };
        
        // Map status names to colors
        const backgroundColors = statuses.map(status => statusColors[status.toLowerCase()] || 'rgba(108, 117, 125, 0.8)');
        
        // Create the chart
        const orderChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: statuses.map(s => s.charAt(0).toUpperCase() + s.slice(1).toLowerCase()),
                datasets: [{
                    data: counts,
                    backgroundColor: backgroundColors,
                    borderColor: 'rgba(24, 24, 24, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            color: 'rgba(255, 255, 255, 0.7)'
                        }
                    },
                    title: {
                        display: true,
                        text: 'Order Status',
                        color: 'rgba(255, 255, 255, 0.9)',
                        font: {
                            size: 16
                        }
                    }
                }
            }
        });
    }
    
    // Update supply chain visualization 
    function updateSupplyChain() {
        const supplyChain = document.querySelector('.supply-chain');
        if (!supplyChain) return;
        
        const activeStep = supplyChain.getAttribute('data-active-step');
        const steps = supplyChain.querySelectorAll('.supply-chain-step');
        
        steps.forEach((step, index) => {
            if (index <= parseInt(activeStep)) {
                step.classList.add('active');
            } else {
                step.classList.remove('active');
            }
        });
    }
    
    // Update low stock warnings
    function updateLowStockWarnings() {
        const lowStockItems = document.querySelectorAll('.low-stock-item');
        if (lowStockItems.length > 0) {
            const lowStockAlert = document.getElementById('low-stock-alert');
            if (lowStockAlert) {
                lowStockAlert.style.display = 'block';
                lowStockAlert.querySelector('.badge').textContent = lowStockItems.length;
            }
        }
    }
    
    // Initialize dashboard components
    updateSupplyChain();
    updateLowStockWarnings();
});
