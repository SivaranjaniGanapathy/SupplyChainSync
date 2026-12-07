document.addEventListener('DOMContentLoaded', function() {
    const dropArea = document.getElementById('drop-area');
    const fileInput = document.getElementById('image');
    const previewContainer = document.getElementById('image-preview-container');
    const previewImage = document.getElementById('image-preview');
    const removeButton = document.getElementById('remove-image');
    
    if (!dropArea || !fileInput) return;
    
    // Prevent default behaviors for drag events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    // Highlight drop area when dragging over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, unhighlight, false);
    });
    
    function highlight() {
        dropArea.classList.add('highlight');
    }
    
    function unhighlight() {
        dropArea.classList.remove('highlight');
    }
    
    // Handle dropped files
    dropArea.addEventListener('drop', handleDrop, false);
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        
        if (files.length) {
            fileInput.files = files;
            updatePreview(files[0]);
        }
    }
    
    // Handle file selection via the file input
    fileInput.addEventListener('change', function() {
        if (this.files.length) {
            updatePreview(this.files[0]);
        }
    });
    
    // Handle remove button click
    if (removeButton) {
        removeButton.addEventListener('click', function() {
            fileInput.value = '';
            resetPreview();
        });
    }
    
    // Update the image preview
    function updatePreview(file) {
        // Check if the file is an image
        if (!file.type.match('image.*')) {
            alert('Please select an image file (jpg, png, gif)');
            resetPreview();
            return;
        }
        
        // File size validation (max 2MB)
        if (file.size > 2 * 1024 * 1024) {
            alert('File is too large. Maximum file size is 2MB.');
            resetPreview();
            return;
        }
        
        const reader = new FileReader();
        
        reader.addEventListener('load', function() {
            // Show the preview image
            previewImage.src = reader.result;
            previewContainer.style.display = 'block';
            dropArea.classList.add('has-preview');
            
            // Show the remove button
            if (removeButton) {
                removeButton.style.display = 'block';
            }
        });
        
        reader.readAsDataURL(file);
    }
    
    // Reset the preview
    function resetPreview() {
        previewImage.src = '';
        previewContainer.style.display = 'none';
        dropArea.classList.remove('has-preview');
        
        // Hide the remove button
        if (removeButton) {
            removeButton.style.display = 'none';
        }
    }
    
    // Initialize preview for existing images (for edit form)
    const existingImage = document.getElementById('existing-image');
    if (existingImage && existingImage.getAttribute('data-image-path')) {
        previewImage.src = existingImage.getAttribute('data-image-path');
        previewContainer.style.display = 'block';
        dropArea.classList.add('has-preview');
        if (removeButton) {
            removeButton.style.display = 'block';
        }
    }
});