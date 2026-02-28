# Animal Image ML Prediction System 🐾

A full-stack deep learning application for animal image classification with a web interface for training CNN models and making predictions. Built with Flask, TensorFlow, and MobileNetV2.

## 🌟 Features

- **Upload Images**: Upload multiple animal images through the web interface
- **Train Deep Learning Model**: Train a CNN using transfer learning (MobileNetV2)
- **Make Predictions**: Real-time image predictions with confidence scores
- **Model Status**: View training/validation accuracy and model information
- **Responsive UI**: Modern, gradient-based design with image previews
- **Deploy Ready**: Configured for Render deployment

## 🚀 Quick Start

### Local Development

1. **Clone or navigate to the project directory**
   ```bash
   cd Animal_ML_Project
   ```

2. **Install dependencies**
   ```bash
   python3 -m pip install --user Flask flask-cors tensorflow Pillow numpy gunicorn
   ```

3. **Run the application**
   ```bash
   python3 app.py
   ```

4. **Open your browser**
   Navigate to `http://localhost:5000`

## 📊 How to Use

### Step 1: Upload Images
1. Enter an animal class name (e.g., "dog", "cat", "bird")
2. Select 5-20 images of that animal
3. Click "Upload Images"
4. Repeat for at least 2 different animal classes

### Step 2: Train Model
1. Once you have uploaded images for multiple classes (minimum 2 classes, 10 images total)
2. Click "Train Model"
3. Wait 1-3 minutes for training to complete
4. View training and validation accuracy

### Step 3: Make Predictions
1. Select a new image of an animal
2. Click "Predict Animal"
3. View the prediction with confidence scores for all classes

## 🖼️ Image Requirements

- **Formats**: PNG, JPG, JPEG, GIF, BMP
- **Quantity**: At least 5-10 images per class for decent accuracy
- **Quality**: Clear images with the animal visible
- **Size**: Any size (automatically resized to 224x224)
- **Classes**: Minimum 2 animal classes required

## 🌐 Deploy to Render

1. **Create a new Web Service on Render**

2. **Connect your GitHub repository** or upload code

3. **Configure the service:**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Environment**: Python 3

4. **Deploy!** Your app will be live at `https://your-app.onrender.com`

### Environment Variables (Optional)
- `PORT`: Port number (default: 5000)

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **DL Framework**: TensorFlow/Keras
- **Model**: MobileNetV2 (Transfer Learning)
- **Frontend**: HTML5, CSS3, JavaScript
- **Image Processing**: Pillow (PIL)
- **Deployment**: Gunicorn, Render

## 📂 Project Structure

```
Animal_ML_Project/
├── app.py                 # Flask backend with ML endpoints
├── requirements.txt       # Python dependencies
├── Procfile              # Render deployment config
├── sample_dataset.csv    # Example dataset
├── static/
│   ├── index.html        # Main frontend page
│   ├── styles.css        # Styling
│   └── script.js         # Frontend logic
├── models/               # Saved models (created at runtime)
└── uploads/              # Uploaded datasets (created at runtime)
```

## 🔌 API Endpoints

- `POST /api/upload` - Upload dataset
- `POST /api/train` - Train model
- `POST /api/predict` - Make predictions
- `GET /api/model-info` - Get model information

## 🎨 Features

- Beautiful gradient UI
- Real-time model status
- Accuracy metrics
- Confidence scores
- Probability distribution for all classes
- Responsive design

## 📝 Notes

- Models are saved in the `models/` directory
- Uploaded datasets are stored in `uploads/`
- Both directories are created automatically
- The model uses Random Forest with 100 estimators

## 🤝 Contributing

Feel free to fork, improve, and submit pull requests!

## 📄 License

MIT License - feel free to use this project for learning or production.

---

Built with ❤️ using Flask & scikit-learn
