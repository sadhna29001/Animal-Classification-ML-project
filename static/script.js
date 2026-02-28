const API_URL = window.location.origin;

// Load model status on page load
document.addEventListener('DOMContentLoaded', () => {
    loadModelStatus();
    setupImagePreviews();
});

function setupImagePreviews() {
    const imageFiles = document.getElementById('image-files');
    const predictImage = document.getElementById('predict-image');
    
    if (imageFiles) {
        imageFiles.addEventListener('change', (e) => {
            previewImages(e.target.files, 'image-preview');
        });
    }
    
    if (predictImage) {
        predictImage.addEventListener('change', (e) => {
            previewImages(e.target.files, 'predict-preview');
        });
    }
}

function previewImages(files, containerId) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    
    Array.from(files).forEach(file => {
        const reader = new FileReader();
        reader.onload = (e) => {
            const img = document.createElement('img');
            img.src = e.target.result;
            img.className = 'preview-image';
            container.appendChild(img);
        };
        reader.readAsDataURL(file);
    });
}

async function loadModelStatus() {
    try {
        const response = await fetch(`${API_URL}/api/model-info`);
        const data = await response.json();
        
        const statusContent = document.getElementById('status-content');
        
        if (data.trained) {
            statusContent.innerHTML = `
                <div class="status-details">
                    <div class="status-item">
                        <span class="status-label">Status:</span>
                        <span class="status-value">✅ Trained</span>
                    </div>
                    <div class="status-item">
                        <span class="status-label">Training Accuracy:</span>
                        <span class="status-value">${(data.accuracy * 100).toFixed(2)}%</span>
                    </div>
                    <div class="status-item">
                        <span class="status-label">Validation Accuracy:</span>
                        <span class="status-value">${(data.val_accuracy * 100).toFixed(2)}%</span>
                    </div>
                    <div class="status-item">
                        <span class="status-label">Classes:</span>
                        <span class="status-value">${data.classes.join(', ')}</span>
                    </div>
                    <div class="status-item">
                        <span class="status-label">Total Images:</span>
                        <span class="status-value">${data.total_images}</span>
                    </div>
                    <div class="status-item">
                        <span class="status-label">Trained At:</span>
                        <span class="status-value">${new Date(data.trained_at).toLocaleString()}</span>
                    </div>
                </div>
            `;
        } else {
            let html = '<p class="status-text">No model trained yet</p>';
            
            if (data.uploaded_classes && Object.keys(data.uploaded_classes).length > 0) {
                html += '<div class="status-details"><h4>Uploaded Classes:</h4>';
                for (const [className, count] of Object.entries(data.uploaded_classes)) {
                    html += `
                        <div class="status-item">
                            <span class="status-label">${className}:</span>
                            <span class="status-value">${count} images</span>
                        </div>
                    `;
                }
                html += '</div>';
            }
            
            statusContent.innerHTML = html;
        }
    } catch (error) {
        console.error('Error loading model status:', error);
    }
}

async function uploadImages() {
    const className = document.getElementById('class-name').value.trim();
    const fileInput = document.getElementById('image-files');
    const resultDiv = document.getElementById('upload-result');
    
    if (!className) {
        showResult(resultDiv, 'Please enter an animal class name', 'error');
        return;
    }
    
    if (!fileInput.files || fileInput.files.length === 0) {
        showResult(resultDiv, 'Please select at least one image', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('class_name', className);
    
    Array.from(fileInput.files).forEach(file => {
        formData.append('files', file);
    });
    
    try {
        showResult(resultDiv, 'Uploading images...', 'info');
        
        const response = await fetch(`${API_URL}/api/upload`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            let message = `✅ ${data.message}!<br>`;
            message += `<strong>Class:</strong> ${data.class}<br>`;
            message += `<strong>Uploaded:</strong> ${data.uploaded} images<br><br>`;
            message += `<strong>Total Images by Class:</strong><br>`;
            for (const [cls, count] of Object.entries(data.class_counts)) {
                message += `&nbsp;&nbsp;${cls}: ${count} images<br>`;
            }
            showResult(resultDiv, message, 'success');
            
            // Clear inputs
            document.getElementById('class-name').value = '';
            fileInput.value = '';
            document.getElementById('image-preview').innerHTML = '';
            
            // Reload status
            loadModelStatus();
        } else {
            showResult(resultDiv, `❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showResult(resultDiv, `❌ Error: ${error.message}`, 'error');
    }
}

async function trainModel() {
    const resultDiv = document.getElementById('train-result');
    const progressDiv = document.getElementById('training-progress');
    
    try {
        showResult(resultDiv, 'Initializing training... This may take 1-3 minutes.', 'info');
        progressDiv.style.display = 'block';
        
        const response = await fetch(`${API_URL}/api/train`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        progressDiv.style.display = 'none';
        
        if (response.ok) {
            let message = `✅ Model trained successfully!<br>`;
            message += `<strong>Training Accuracy:</strong> ${(data.accuracy * 100).toFixed(2)}%<br>`;
            message += `<strong>Validation Accuracy:</strong> ${(data.val_accuracy * 100).toFixed(2)}%<br>`;
            message += `<strong>Classes:</strong> ${data.classes.join(', ')}<br>`;
            message += `<strong>Total Images:</strong> ${data.total_images}<br>`;
            message += `<strong>Epochs:</strong> ${data.epochs}`;
            showResult(resultDiv, message, 'success');
            
            // Reload model status
            loadModelStatus();
        } else {
            showResult(resultDiv, `❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        progressDiv.style.display = 'none';
        showResult(resultDiv, `❌ Error: ${error.message}`, 'error');
    }
}

async function makePrediction() {
    const fileInput = document.getElementById('predict-image');
    const resultDiv = document.getElementById('prediction-result');
    
    if (!fileInput.files || fileInput.files.length === 0) {
        showResult(resultDiv, 'Please select an image to predict', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    try {
        showResult(resultDiv, 'Making prediction...', 'info');
        
        const response = await fetch(`${API_URL}/api/predict`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            let html = `
                <div class="prediction-output">
                    <h3>🎯 Prediction Result</h3>
                    <div class="prediction-main">🐾 ${data.prediction.toUpperCase()}</div>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: ${data.confidence * 100}%">
                            ${(data.confidence * 100).toFixed(1)}%
                        </div>
                    </div>
                    <div class="probabilities">
                        <strong>All Probabilities:</strong><br>
            `;
            
            // Sort probabilities by value
            const sortedProbs = Object.entries(data.probabilities).sort((a, b) => b[1] - a[1]);
            
            for (const [animal, prob] of sortedProbs) {
                html += `
                    <div class="prob-item">
                        <span>${animal}</span>
                        <span>${(prob * 100).toFixed(1)}%</span>
                    </div>
                `;
            }
            
            html += '</div></div>';
            
            resultDiv.innerHTML = html;
            resultDiv.className = 'result-box';
            resultDiv.style.display = 'block';
        } else {
            showResult(resultDiv, `❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showResult(resultDiv, `❌ Error: ${error.message}`, 'error');
    }
}

async function clearData() {
    if (!confirm('Are you sure you want to clear all training data? This cannot be undone.')) {
        return;
    }
    
    const resultDiv = document.getElementById('upload-result');
    
    try {
        showResult(resultDiv, 'Clearing data...', 'info');
        
        const response = await fetch(`${API_URL}/api/clear-data`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showResult(resultDiv, '✅ ' + data.message, 'success');
            loadModelStatus();
        } else {
            showResult(resultDiv, `❌ Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showResult(resultDiv, `❌ Error: ${error.message}`, 'error');
    }
}

function showResult(element, message, type) {
    element.innerHTML = message;
    element.className = `result-box ${type}`;
    element.style.display = 'block';
}
