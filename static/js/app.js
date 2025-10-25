/**
 * Human Detection Web Interface - JavaScript
 * Handles all client-side interactions and API calls
 */

class DetectionApp {
    constructor() {
        this.isCameraRunning = false;
        this.currentModel = 'selfie_segmentation';
        this.backgroundRemoval = true;
        this.backgroundColor = '#00ff00';
        
        this.initializeElements();
        this.bindEvents();
        this.loadStatus();
    }
    
    initializeElements() {
        // Video elements
        this.videoFeed = document.getElementById('video-feed');
        this.statusIndicator = document.getElementById('status-indicator');
        this.statusText = document.getElementById('status-text');
        
        // Control buttons
        this.startButton = document.getElementById('start-camera');
        this.stopButton = document.getElementById('stop-camera');
        
        // Form elements
        this.modelSelect = document.getElementById('model-select');
        this.backgroundToggle = document.getElementById('background-toggle');
        this.backgroundColorInput = document.getElementById('bg-color');
        this.backgroundImageInput = document.getElementById('bg-image');
        this.backgroundPreviewGrid = document.getElementById('background-preview-grid');
        this.customImagePreview = document.getElementById('custom-image-preview');
        this.customImageThumbnail = document.getElementById('custom-image-thumbnail');
        this.customImageClose = document.querySelector('.custom-image-close');
        this.fpsToggle = document.getElementById('fps-toggle');
        
        
        // FPS elements
        this.fpsDisplay = document.getElementById('fps-display');
        this.fpsText = document.getElementById('fps-text');
        
        // Background information elements
        this.employeeName = document.getElementById('employee-name');
        this.employeePosition = document.getElementById('employee-position');
        this.companyName = document.getElementById('company-name');
        this.contactInfo = document.getElementById('contact-info');
        this.location = document.getElementById('location');
        this.privacyLevel = document.getElementById('privacy-level');
        this.showInfoToggle = document.getElementById('show-info-toggle');
        
        // Status elements
        this.currentModelSpan = document.getElementById('current-model');
        this.bgStatusSpan = document.getElementById('bg-status');
        this.cameraStatusSpan = document.getElementById('camera-status');
        
        // Loading overlay
        this.loadingOverlay = document.getElementById('loading-overlay');
    }
    
    bindEvents() {
        // Camera controls
        this.startButton.addEventListener('click', () => this.startCamera());
        this.stopButton.addEventListener('click', () => this.stopCamera());
        
        // Model selection
        this.modelSelect.addEventListener('change', (e) => this.changeModel(e.target.value));
        
        // Background controls
        this.backgroundToggle.addEventListener('change', (e) => this.toggleBackgroundRemoval(e.target.checked));
        this.backgroundColorInput.addEventListener('change', (e) => this.changeBackgroundColor(e.target.value));
        this.backgroundImageInput.addEventListener('change', (e) => this.handleBackgroundImage(e));
        // Background preview grid events
        this.backgroundPreviewGrid.addEventListener('click', (e) => this.handlePreviewClick(e));
        
        // Custom image close button
        this.customImageClose.addEventListener('click', (e) => this.handleCustomImageRemove(e));
        
        // FPS controls
        this.fpsToggle.addEventListener('change', (e) => this.toggleFpsDisplay(e.target.checked));
        
        // Background information controls
        this.employeeName.addEventListener('input', () => this.updateBackgroundInfo());
        this.employeePosition.addEventListener('input', () => this.updateBackgroundInfo());
        this.companyName.addEventListener('input', () => this.updateBackgroundInfo());
        this.contactInfo.addEventListener('input', () => this.updateBackgroundInfo());
        this.location.addEventListener('input', () => this.updateBackgroundInfo());
        this.privacyLevel.addEventListener('change', () => this.updateBackgroundInfo());
        this.showInfoToggle.addEventListener('change', () => this.updateBackgroundInfo());
        
        
        // Handle page visibility changes
        document.addEventListener('visibilitychange', () => {
            if (document.hidden && this.isCameraRunning) {
                console.log('Page hidden, camera continues running');
            }
        });
        
        // Handle sticky video scroll behavior
        this.setupStickyVideo();
    }
    
    async startCamera() {
        this.showLoading('Starting camera...');
        
        try {
            const response = await fetch('/start_camera', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.isCameraRunning = true;
                this.updateCameraStatus(true);
                this.startButton.disabled = true;
                this.stopButton.disabled = false;
                
                // Start video feed
                this.videoFeed.src = '/video_feed?' + Date.now();
                this.videoFeed.onload = () => {
                    this.hideLoading();
                    // Start FPS updates if enabled
                    if (this.fpsToggle.checked) {
                        this.startFpsUpdates();
                    }
                };
                
                this.showNotification('Camera started successfully', 'success');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.hideLoading();
            this.showNotification(`Failed to start camera: ${error.message}`, 'error');
            console.error('Camera start error:', error);
        }
    }
    
    async stopCamera() {
        this.showLoading('Stopping camera...');
        
        try {
            const response = await fetch('/stop_camera', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.isCameraRunning = false;
                this.updateCameraStatus(false);
                this.startButton.disabled = false;
                this.stopButton.disabled = true;
                
                // Stop video feed and FPS updates
                this.videoFeed.src = '';
                this.stopFpsUpdates();
                
                this.showNotification('Camera stopped', 'info');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to stop camera: ${error.message}`, 'error');
            console.error('Camera stop error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    async changeModel(model) {
        if (this.currentModel === model) return;
        
        this.showLoading(`Changing to ${model}...`);
        
        try {
            const response = await fetch('/change_model', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ model: model })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.currentModel = model;
                this.currentModelSpan.textContent = model;
                this.showNotification(`Model changed to ${model}`, 'success');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to change model: ${error.message}`, 'error');
            // Revert selection
            this.modelSelect.value = this.currentModel;
            console.error('Model change error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    async toggleBackgroundRemoval(enabled) {
        try {
            const response = await fetch('/toggle_background', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.backgroundRemoval = enabled;
                this.bgStatusSpan.textContent = enabled ? 'ON' : 'OFF';
                this.showNotification(result.message, 'info');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to toggle background removal: ${error.message}`, 'error');
            // Revert toggle
            this.backgroundToggle.checked = !enabled;
            console.error('Background toggle error:', error);
        }
    }
    
    async changeBackgroundColor(color) {
        try {
            // Convert hex to RGB
            const rgb = this.hexToRgb(color);
            
            const response = await fetch('/set_background_color', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ color: rgb })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.backgroundColor = color;
                this.showNotification('Background color updated', 'success');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to change background color: ${error.message}`, 'error');
            console.error('Background color error:', error);
        }
    }
    
    async handleBackgroundImage(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        if (!file.type.startsWith('image/')) {
            this.showNotification('Please select a valid image file', 'error');
            return;
        }
        
        this.showLoading('Uploading background image...');
        
        try {
            const base64 = await this.fileToBase64(file);
            
            const response = await fetch('/set_background_image', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ image: base64 })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification('Background image updated', 'success');
                // Show custom image preview
                this.showCustomImagePreview(file);
                // Clear preset selection when custom image is uploaded
                this.clearPreviewSelection();
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to set background image: ${error.message}`, 'error');
            console.error('Background image error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    handlePreviewClick(e) {
        e.preventDefault();
        e.stopPropagation();
        
        const previewItem = e.target.closest('.background-preview-item');
        const closeButton = e.target.closest('.preview-close');
        
        if (closeButton) {
            // Handle close button click
            this.disablePresetBackground();
        } else if (previewItem) {
            // Handle preview item click
            const filename = previewItem.dataset.filename;
            this.selectPresetBackground(filename, previewItem);
        }
    }
    
    async selectPresetBackground(filename, previewItem) {
        this.showLoading('Loading preset background...');
        
        try {
            const response = await fetch('/set_preset_background', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ filename: filename })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                // Update visual selection
                this.updatePreviewSelection(previewItem);
                this.showNotification(`Background ${filename} loaded`, 'success');
                // Hide custom image preview and clear input when preset is selected
                this.hideCustomImagePreview();
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to load preset background: ${error.message}`, 'error');
            console.error('Preset background error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    async disablePresetBackground() {
        this.showLoading('Disabling preset background...');
        
        try {
            const response = await fetch('/set_preset_background', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ filename: 'disable' })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                // Clear all selections
                this.clearPreviewSelection();
                this.showNotification('Preset background disabled, using color background', 'info');
                // Hide custom image preview
                this.hideCustomImagePreview();
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to disable preset background: ${error.message}`, 'error');
            console.error('Disable preset background error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    updatePreviewSelection(selectedItem) {
        // Remove selection from all items
        this.clearPreviewSelection();
        // Add selection to clicked item
        selectedItem.classList.add('selected');
        // Show cross button for selected item
        this.updateCrossButtonVisibility();
    }
    
    clearPreviewSelection() {
        const allItems = this.backgroundPreviewGrid.querySelectorAll('.background-preview-item');
        allItems.forEach(item => item.classList.remove('selected'));
        // Hide all cross buttons when no selection
        this.updateCrossButtonVisibility();
    }
    
    updateCrossButtonVisibility() {
        const selectedItems = this.backgroundPreviewGrid.querySelectorAll('.background-preview-item.selected');
        const allItems = this.backgroundPreviewGrid.querySelectorAll('.background-preview-item');
        
        // Show cross button only for selected items
        allItems.forEach(item => {
            const closeButton = item.querySelector('.preview-close');
            if (closeButton) {
                if (item.classList.contains('selected')) {
                    closeButton.style.display = 'flex';
                } else {
                    closeButton.style.display = 'none';
                }
            }
        });
    }
    
    setupStickyVideo() {
        const videoSection = document.querySelector('.video-section');
        if (!videoSection) {
            console.log('Video section not found');
            return;
        }
        
        console.log('Setting up sticky video');
        
        // Simple scroll listener for testing
        window.addEventListener('scroll', () => {
            const rect = videoSection.getBoundingClientRect();
            const isSticky = rect.top <= 20;
            
            if (isSticky) {
                videoSection.classList.add('sticky');
            } else {
                videoSection.classList.remove('sticky');
            }
        });
    }
    
    async updateBackgroundInfo() {
        const employeeName = this.employeeName.value;
        const employeePosition = this.employeePosition.value;
        const companyName = this.companyName.value;
        const contactInfo = this.contactInfo.value;
        const location = this.location.value;
        const privacyLevel = this.privacyLevel.value;
        const showInfo = this.showInfoToggle.checked;
        
        try {
            const response = await fetch('/set_background_info', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    employee_name: employeeName,
                    employee_position: employeePosition,
                    company_name: companyName,
                    contact_info: contactInfo,
                    location: location,
                    privacy_level: privacyLevel,
                    show_info: showInfo
                })
            });
            
            const result = await response.json();
            
            if (result.status !== 'success') {
                throw new Error(result.message);
            }
        } catch (error) {
            console.error('Failed to update background information:', error);
        }
    }
    
    showCustomImagePreview(file) {
        // Create object URL for preview
        const imageUrl = URL.createObjectURL(file);
        this.customImageThumbnail.src = imageUrl;
        this.customImagePreview.style.display = 'block';
    }
    
    hideCustomImagePreview() {
        this.customImagePreview.style.display = 'none';
        this.customImageThumbnail.src = '';
        // Clear the file input
        this.backgroundImageInput.value = '';
    }
    
    async handleCustomImageRemove(e) {
        e.preventDefault();
        e.stopPropagation();
        
        this.showLoading('Removing custom background...');
        
        try {
            const response = await fetch('/clear_custom_background', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.hideCustomImagePreview();
                this.showNotification('Custom background removed, using color background', 'info');
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to remove custom background: ${error.message}`, 'error');
            console.error('Custom background removal error:', error);
        } finally {
            this.hideLoading();
        }
    }
    
    async toggleFpsDisplay(enabled) {
        try {
            const response = await fetch('/toggle_fps', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification(result.message, 'info');
                // Update FPS display visibility
                this.fpsDisplay.style.display = enabled ? 'flex' : 'none';
                
                // Start or stop FPS updates based on toggle state
                if (enabled && this.isCameraRunning) {
                    this.startFpsUpdates();
                } else {
                    this.stopFpsUpdates();
                }
            } else {
                throw new Error(result.message);
            }
        } catch (error) {
            this.showNotification(`Failed to toggle FPS display: ${error.message}`, 'error');
            // Revert toggle on error
            this.fpsToggle.checked = !enabled;
            console.error('FPS toggle error:', error);
        }
    }
    
    async loadStatus() {
        try {
            const response = await fetch('/get_status');
            const status = await response.json();
            
            this.currentModel = status.model;
            this.backgroundRemoval = status.background_removal;
            this.isCameraRunning = status.camera_running;
            
            // Update UI
            this.modelSelect.value = this.currentModel;
            this.currentModelSpan.textContent = this.currentModel;
            this.backgroundToggle.checked = this.backgroundRemoval;
            this.bgStatusSpan.textContent = this.backgroundRemoval ? 'ON' : 'OFF';
            this.updateCameraStatus(this.isCameraRunning);
            
            // Update FPS display
            this.fpsToggle.checked = status.show_fps;
            this.fpsDisplay.style.display = status.show_fps ? 'flex' : 'none';
            this.fpsText.textContent = `${status.current_fps} FPS`;
            
            // Update background information
            this.employeeName.value = status.employee_name || '';
            this.employeePosition.value = status.employee_position || '';
            this.companyName.value = status.company_name || '';
            this.contactInfo.value = status.contact_info || '';
            this.location.value = status.location || '';
            this.privacyLevel.value = status.privacy_level || 'medium';
            this.showInfoToggle.checked = status.show_info || false;
            
            
            // Clear preview selection on load (will be set by user interaction)
            this.clearPreviewSelection();
            
            // Update button states
            this.startButton.disabled = this.isCameraRunning;
            this.stopButton.disabled = !this.isCameraRunning;
            
            // Start video feed if camera is running
            if (this.isCameraRunning) {
                this.videoFeed.src = '/video_feed?' + Date.now();
                // Start FPS updates if enabled
                if (status.show_fps) {
                    this.startFpsUpdates();
                }
            }
            
        } catch (error) {
            console.error('Failed to load status:', error);
        }
    }
    
    updateCameraStatus(running) {
        this.cameraStatusSpan.textContent = running ? 'On' : 'Off';
        
        if (running) {
            this.statusIndicator.classList.add('active');
            this.statusText.textContent = 'Camera On';
        } else {
            this.statusIndicator.classList.remove('active');
            this.statusText.textContent = 'Camera Off';
        }
    }
    
    startFpsUpdates() {
        // Clear any existing interval
        if (this.fpsUpdateInterval) {
            clearInterval(this.fpsUpdateInterval);
        }
        
        // Update FPS every second
        this.fpsUpdateInterval = setInterval(async () => {
            if (this.isCameraRunning && this.fpsToggle.checked) {
                try {
                    const response = await fetch('/get_status');
                    const status = await response.json();
                    this.fpsText.textContent = `${status.current_fps} FPS`;
                    this.cpuText.textContent = `${status.cpu_usage}%`;
                    this.gpuText.textContent = `${status.gpu_usage}%`;
                    this.memoryText.textContent = `${status.memory_usage}%`;
                } catch (error) {
                    console.error('Failed to update FPS:', error);
                }
            }
        }, 1000);
    }
    
    stopFpsUpdates() {
        if (this.fpsUpdateInterval) {
            clearInterval(this.fpsUpdateInterval);
            this.fpsUpdateInterval = null;
        }
    }
    
    
    showLoading(message = 'Processing...') {
        this.loadingOverlay.querySelector('p').textContent = message;
        this.loadingOverlay.classList.add('show');
    }
    
    hideLoading() {
        this.loadingOverlay.classList.remove('show');
    }
    
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <i class="fas fa-${this.getNotificationIcon(type)}"></i>
            <span>${message}</span>
        `;
        
        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${this.getNotificationColor(type)};
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1001;
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 500;
            animation: slideInRight 0.3s ease-out;
            max-width: 300px;
        `;
        
        document.body.appendChild(notification);
        
        // Auto remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease-in';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
    
    getNotificationIcon(type) {
        const icons = {
            'success': 'check-circle',
            'error': 'exclamation-circle',
            'info': 'info-circle',
            'warning': 'exclamation-triangle'
        };
        return icons[type] || 'info-circle';
    }
    
    getNotificationColor(type) {
        const colors = {
            'success': '#4CAF50',
            'error': '#f44336',
            'info': '#2196F3',
            'warning': '#ff9800'
        };
        return colors[type] || '#2196F3';
    }
    
    hexToRgb(hex) {
        const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
        return result ? [
            parseInt(result[1], 16),  // Red
            parseInt(result[2], 16),  // Green  
            parseInt(result[3], 16)  // Blue
        ] : [0, 255, 0];
    }
    
    fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onload = () => resolve(reader.result);
            reader.onerror = error => reject(error);
        });
    }
}

// Add CSS animations for notifications
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DetectionApp();
});
