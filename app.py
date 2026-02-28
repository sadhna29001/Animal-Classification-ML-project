from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
import os
import json
from datetime import datetime
from PIL import Image
import pickle
import shutil
from werkzeug.utils import secure_filename
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.decomposition import PCA
from scipy import ndimage

app = Flask(__name__, static_folder='static')
CORS(app)

# Create necessary directories
os.makedirs('models', exist_ok=True)
os.makedirs('uploads', exist_ok=True)
os.makedirs('uploads/training', exist_ok=True)
os.makedirs('static', exist_ok=True)

MODEL_PATH = 'models/animal_model.pkl'
SCALER_PATH = 'models/scaler.pkl'
PCA_PATH = 'models/pca.pkl'
TRAINING_INFO_PATH = 'models/training_info.json'
UPLOAD_FOLDER = 'uploads/training'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'avif', 'webp'}
IMG_SIZE = (224, 224)  # Increased resolution for better feature extraction

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/upload', methods=['POST'])
def upload_images():
    """Upload images for training"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        animal_class = request.form.get('class_name', 'unknown')
        
        if not animal_class or animal_class == 'unknown':
            return jsonify({'error': 'Please provide a class name (animal type)'}), 400
        
        if not files or len(files) == 0:
            return jsonify({'error': 'No files selected'}), 400
        
        # Create class directory
        class_dir = os.path.join(UPLOAD_FOLDER, secure_filename(animal_class))
        os.makedirs(class_dir, exist_ok=True)
        
        saved_files = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                
                # Convert AVIF/WebP to JPG for compatibility
                if filename.lower().endswith(('.avif', '.webp')):
                    try:
                        # Try to open and convert to JPG
                        temp_img = Image.open(file.stream).convert('RGB')
                        filename = os.path.splitext(filename)[0] + '.jpg'
                        filepath = os.path.join(class_dir, filename)
                        temp_img.save(filepath, 'JPEG', quality=95)
                        saved_files.append(filename)
                    except Exception as e:
                        print(f"Failed to convert {filename}: {e}")
                        continue
                else:
                    filepath = os.path.join(class_dir, filename)
                    file.save(filepath)
                    saved_files.append(filename)
        
        # Count total images per class
        class_counts = {}
        for class_name in os.listdir(UPLOAD_FOLDER):
            class_path = os.path.join(UPLOAD_FOLDER, class_name)
            if os.path.isdir(class_path):
                count = len([f for f in os.listdir(class_path) if allowed_file(f)])
                class_counts[class_name] = count
        
        return jsonify({
            'message': f'Successfully uploaded {len(saved_files)} images',
            'class': animal_class,
            'uploaded': len(saved_files),
            'class_counts': class_counts
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
def extract_features(image_path):
    """Extract comprehensive features from an image using advanced computer vision techniques"""
    try:
        img = Image.open(image_path).convert('RGB')
    except Exception as e:
        raise Exception(f"Unable to process image format: {e}")
    
    img = img.resize(IMG_SIZE)
    img_array = np.array(img, dtype=np.float32) / 255.0  # Normalize to [0, 1]
    
    features_list = []
    
    # === 1. Enhanced Color Features ===
    # Color histograms with more bins (64 bins per channel)
    for channel in range(3):
        hist = np.histogram(img_array[:,:,channel], bins=64, range=(0, 1))[0]
        features_list.extend(hist / (np.sum(hist) + 1e-7))
    
    # Color moments for each channel (mean, std, skewness, kurtosis)
    for channel in range(3):
        channel_data = img_array[:,:,channel].flatten()
        features_list.append(np.mean(channel_data))
        features_list.append(np.std(channel_data))
        features_list.append(np.mean((channel_data - np.mean(channel_data))**3))  # skewness
        features_list.append(np.mean((channel_data - np.mean(channel_data))**4))  # kurtosis
    
    # === 2. HOG-like Features (Histogram of Oriented Gradients) ===
    gray = np.mean(img_array, axis=2)
    
    # Compute gradients
    grad_x = ndimage.sobel(gray, axis=1)
    grad_y = ndimage.sobel(gray, axis=0)
    
    # Compute gradient magnitude and orientation
    magnitude = np.sqrt(grad_x**2 + grad_y**2)
    orientation = np.arctan2(grad_y, grad_x) * (180 / np.pi) % 180
    
    # Create histogram of oriented gradients (9 bins for orientation)
    hog_hist, _ = np.histogram(orientation, bins=9, range=(0, 180), weights=magnitude)
    features_list.extend(hog_hist / (np.sum(hog_hist) + 1e-7))
    
    # Edge statistics
    features_list.append(np.mean(magnitude))
    features_list.append(np.std(magnitude))
    features_list.append(np.max(magnitude))
    
    # === 3. Advanced Texture Features ===
    # Multi-scale texture analysis
    patch_sizes = [8, 16, 32]
    for patch_size in patch_sizes:
        texture_features = []
        for i in range(0, IMG_SIZE[0] - patch_size, patch_size):
            for j in range(0, IMG_SIZE[1] - patch_size, patch_size):
                patch = gray[i:i+patch_size, j:j+patch_size]
                texture_features.append(np.std(patch))
                texture_features.append(np.mean(np.abs(ndimage.sobel(patch))))
        
        # Statistical summary of textures
        features_list.append(np.mean(texture_features))
        features_list.append(np.std(texture_features))
        features_list.append(np.max(texture_features))
        features_list.append(np.min(texture_features))
    
    # === 4. Local Binary Pattern-like Features ===
    # Simplified LBP using difference of neighbors
    lbp_like = np.zeros_like(gray)
    for i in range(1, gray.shape[0]-1):
        for j in range(1, gray.shape[1]-1):
            center = gray[i, j]
            lbp_like[i, j] = np.sum(gray[i-1:i+2, j-1:j+2] > center)
    
    lbp_hist, _ = np.histogram(lbp_like, bins=10, range=(0, 9))
    features_list.extend(lbp_hist / (np.sum(lbp_hist) + 1e-7))
    
    # === 5. Spatial Color Distribution ===
    # Divide image into 4x4 grid and compute color stats per region
    grid_size = 4
    region_h = IMG_SIZE[0] // grid_size
    region_w = IMG_SIZE[1] // grid_size
    
    for i in range(grid_size):
        for j in range(grid_size):
            region = img_array[i*region_h:(i+1)*region_h, j*region_w:(j+1)*region_w, :]
            for channel in range(3):
                features_list.append(np.mean(region[:,:,channel]))
                features_list.append(np.std(region[:,:,channel]))
    
    # === 6. Frequency Domain Features ===
    # FFT features for texture analysis
    fft = np.fft.fft2(gray)
    fft_magnitude = np.abs(np.fft.fftshift(fft))
    
    # Radial frequency bands
    center_x, center_y = fft_magnitude.shape[0]//2, fft_magnitude.shape[1]//2
    y, x = np.ogrid[:fft_magnitude.shape[0], :fft_magnitude.shape[1]]
    distances = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    
    for radius in [10, 30, 60, 100]:
        mask = (distances >= radius - 10) & (distances < radius + 10)
        features_list.append(np.mean(fft_magnitude[mask]))
    
    # === 7. Global Image Statistics ===
    features_list.append(np.mean(gray))
    features_list.append(np.std(gray))
    features_list.append(np.median(gray))
    features_list.append(np.percentile(gray, 25))
    features_list.append(np.percentile(gray, 75))
    
    # Contrast and brightness
    features_list.append(np.max(gray) - np.min(gray))  # Dynamic range
    
    return np.array(features_list, dtype=np.float32)

@app.route('/api/train', methods=['POST'])
def train_model():
    """Train the animal prediction model on uploaded images"""
    try:
        # Check if we have uploaded images
        if not os.path.exists(UPLOAD_FOLDER) or len(os.listdir(UPLOAD_FOLDER)) == 0:
            return jsonify({'error': 'Please upload training images first'}), 400
        
        # Count classes and images
        classes = sorted([d for d in os.listdir(UPLOAD_FOLDER) if os.path.isdir(os.path.join(UPLOAD_FOLDER, d))])
        
        if len(classes) < 2:
            return jsonify({'error': 'Please upload images for at least 2 animal classes'}), 400
        
        # Extract features from all images
        X = []
        y = []
        
        for class_idx, class_name in enumerate(classes):
            class_path = os.path.join(UPLOAD_FOLDER, class_name)
            images = [f for f in os.listdir(class_path) if allowed_file(f)]
            
            for img_name in images:
                img_path = os.path.join(class_path, img_name)
                try:
                    features = extract_features(img_path)
                    X.append(features)
                    y.append(class_idx)
                except Exception as e:
                    print(f"Error processing {img_path}: {e}")
                    continue
        
        if len(X) < 10:
            return jsonify({'error': 'Please upload at least 10 valid images total'}), 400
        
        X = np.array(X)
        y = np.array(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Apply PCA for dimensionality reduction and noise removal
        n_components = min(150, X_train_scaled.shape[0] - 1, X_train_scaled.shape[1])
        pca = PCA(n_components=n_components, random_state=42)
        X_train_pca = pca.fit_transform(X_train_scaled)
        X_test_pca = pca.transform(X_test_scaled)
        
        print(f"Features reduced from {X_train_scaled.shape[1]} to {n_components}")
        print(f"Explained variance: {np.sum(pca.explained_variance_ratio_):.2%}")
        
        # Train ensemble of classifiers for better accuracy
        # SVM with RBF kernel (excellent for image classification)
        svm_model = SVC(kernel='rbf', C=10, gamma='scale', probability=True, random_state=42)
        
        # Random Forest (good for complex patterns)
        rf_model = RandomForestClassifier(
            n_estimators=200, 
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42, 
            n_jobs=-1
        )
        
        # Voting classifier (combines both models)
        model = VotingClassifier(
            estimators=[('svm', svm_model), ('rf', rf_model)],
            voting='soft',
            weights=[2, 1]  # SVM gets higher weight
        )
        
        print("Training ensemble model...")
        model.fit(X_train_pca, y_train)
        
        # Evaluate
        train_acc = model.score(X_train_pca, y_train)
        test_acc = model.score(X_test_pca, y_test)
        
        # Cross-validation for more reliable accuracy estimate
        cv_scores = cross_val_score(model, X_train_pca, y_train, cv=3)
        cv_mean = np.mean(cv_scores)
        
        print(f"Training accuracy: {train_acc:.2%}")
        print(f"Validation accuracy: {test_acc:.2%}")
        print(f"Cross-validation accuracy: {cv_mean:.2%} (+/- {np.std(cv_scores):.2%})")
        
        # Save model, scaler, and PCA
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(model, f)
        
        with open(SCALER_PATH, 'wb') as f:
            pickle.dump(scaler, f)
        
        with open(PCA_PATH, 'wb') as f:
            pickle.dump(pca, f)
        
        # Save training info
        training_info = {
            'accuracy': float(train_acc),
            'val_accuracy': float(test_acc),
            'cv_accuracy': float(cv_mean),
            'cv_std': float(np.std(cv_scores)),
            'classes': classes,
            'trained_at': datetime.now().isoformat(),
            'total_images': len(X),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'n_features': X_train_pca.shape[1],
            'model_type': 'SVM + Random Forest Ensemble'
        }
        
        with open(TRAINING_INFO_PATH, 'w') as f:
            json.dump(training_info, f)
        
        return jsonify({
            'message': 'Model trained successfully with enhanced features',
            'accuracy': train_acc,
            'val_accuracy': test_acc,
            'cv_accuracy': cv_mean,
            'classes': classes,
            'total_images': len(X),
            'model_type': 'SVM + RandomForest Ensemble'
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Make predictions on uploaded image"""
    try:
        # Check if model exists
        if not os.path.exists(MODEL_PATH) or not os.path.exists(TRAINING_INFO_PATH):
            return jsonify({'error': 'Model not trained yet. Please train the model first.'}), 400
        
        if 'file' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload an image.'}), 400
        
        # Save temp file and handle AVIF/WebP conversion
        temp_path = os.path.join('uploads', 'temp_predict.jpg')
        
        if file.filename.lower().endswith(('.avif', '.webp')):
            # Convert to JPG
            try:
                temp_img = Image.open(file.stream).convert('RGB')
                temp_img.save(temp_path, 'JPEG', quality=95)
            except Exception as e:
                return jsonify({'error': f'Failed to process image: {str(e)}'}), 400
        else:
            file.save(temp_path)
        
        # Load model, scaler, PCA and training info
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        
        with open(SCALER_PATH, 'rb') as f:
            scaler = pickle.load(f)
        
        with open(PCA_PATH, 'rb') as f:
            pca = pickle.load(f)
        
        with open(TRAINING_INFO_PATH, 'r') as f:
            training_info = json.load(f)
        
        # Extract features
        features = extract_features(temp_path)
        features_scaled = scaler.transform([features])
        features_pca = pca.transform(features_scaled)
        
        # Make prediction
        prediction_idx = model.predict(features_pca)[0]
        prediction_proba = model.predict_proba(features_pca)[0]
        
        # Get class names
        classes = training_info['classes']
        
        # Create probabilities dictionary
        probabilities = {}
        for idx, class_name in enumerate(classes):
            probabilities[class_name] = float(prediction_proba[idx])
        
        # Get top prediction
        top_class = classes[prediction_idx]
        confidence = float(prediction_proba[prediction_idx])
        
        # Clean up temp file
        os.remove(temp_path)
        
        return jsonify({
            'prediction': top_class,
            'confidence': confidence,
            'probabilities': probabilities
        }), 200
    
    except Exception as e:
        if os.path.exists('uploads/temp_predict.jpg'):
            os.remove('uploads/temp_predict.jpg')
        return jsonify({'error': str(e)}), 500

@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get information about the trained model"""
    try:
        if not os.path.exists(TRAINING_INFO_PATH):
            # Check if there are uploaded images
            class_counts = {}
            if os.path.exists(UPLOAD_FOLDER):
                for class_name in os.listdir(UPLOAD_FOLDER):
                    class_path = os.path.join(UPLOAD_FOLDER, class_name)
                    if os.path.isdir(class_path):
                        count = len([f for f in os.listdir(class_path) if allowed_file(f)])
                        if count > 0:
                            class_counts[class_name] = count
            
            return jsonify({
                'trained': False,
                'uploaded_classes': class_counts
            }), 200
        
        with open(TRAINING_INFO_PATH, 'r') as f:
            info = json.load(f)
        
        info['trained'] = True
        return jsonify(info), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clear-data', methods=['POST'])
def clear_data():
    """Clear uploaded training data"""
    try:
        if os.path.exists(UPLOAD_FOLDER):
            shutil.rmtree(UPLOAD_FOLDER)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        return jsonify({'message': 'Training data cleared successfully'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
