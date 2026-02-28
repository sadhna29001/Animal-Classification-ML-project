# Quick Reference Guide 📋

## Project Structure
```
Animal_ML_Project/
├── app.py                 # Flask backend with ML APIs
├── requirements.txt       # Python dependencies
├── Procfile              # Render deployment config
├── runtime.txt           # Python version for Render
├── setup.sh              # Setup script
├── run.sh                # Run script
├── sample_dataset.csv    # Example dataset
├── README.md             # Full documentation
├── DEPLOYMENT.md         # Deployment guide
├── static/
│   ├── index.html        # Frontend UI
│   ├── styles.css        # Styling
│   └── script.js         # Frontend logic
├── models/               # Saved models (created at runtime)
└── uploads/              # Uploaded datasets (created at runtime)
```

## Quick Commands

### Setup (First Time)
```bash
./setup.sh
```

### Run Application
```bash
./run.sh
```

Or manually:
```bash
source .venv/bin/activate
python app.py
```

### Access Application
```
http://localhost:5000
```

## API Endpoints

### Upload Dataset
```http
POST /api/upload
Content-Type: multipart/form-data
Body: file (CSV)
```

### Train Model
```http
POST /api/train
Content-Type: application/json
Body: {"target_column": "animal"}
```

### Make Prediction
```http
POST /api/predict
Content-Type: application/json
Body: {"features": {"weight": 50, "height": 60, ...}}
```

### Get Model Info
```http
GET /api/model-info
```

## Frontend Workflow

1. **Upload Dataset** → Click "Choose File" → Select CSV → Click "Upload Dataset"
2. **Train Model** → Enter target column name → Click "Train Model"
3. **Make Predictions** → Fill in feature values → Click "🔮 Predict Animal"

## Dataset Requirements

- **Format**: CSV file
- **Structure**: Features as columns, target (animal name) as one column
- **Features**: Can be numeric or categorical
- **Target**: Animal names/types (e.g., dog, cat, bird)

Example:
```csv
weight,height,legs,has_fur,has_tail,animal
50,60,4,1,1,dog
4,25,4,1,1,cat
```

## Model Details

- **Algorithm**: Random Forest Classifier
- **Trees**: 100 estimators
- **Split**: 80% train, 20% test
- **Encoding**: Automatic for categorical features
- **Output**: Prediction + confidence scores

## Deployment to Render

1. Push code to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

2. Create Web Service on Render
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app`

3. Deploy and access your live URL!

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed steps.

## Troubleshooting

### "Model not trained yet"
→ Upload dataset first, then train the model

### "Missing feature: X"
→ Make sure you enter values for all features from your training data

### "No file provided"
→ Select a CSV file before clicking Upload

### App won't start locally
→ Run `./setup.sh` first to install dependencies

### Out of memory during training
→ Use a smaller dataset or upgrade your hardware

## File Descriptions

| File | Purpose |
|------|---------|
| `app.py` | Flask backend with ML endpoints |
| `static/index.html` | Main web interface |
| `static/styles.css` | UI styling with gradients |
| `static/script.js` | Frontend API calls and logic |
| `requirements.txt` | Python package dependencies |
| `Procfile` | Tells Render how to run the app |
| `runtime.txt` | Specifies Python version |
| `sample_dataset.csv` | Example dataset for testing |
| `setup.sh` | One-command setup script |
| `run.sh` | One-command run script |

## Tips

✅ **DO:**
- Use meaningful feature names
- Include enough samples (20+ per class)
- Test with sample dataset first
- Check model accuracy before using predictions

❌ **DON'T:**
- Upload non-CSV files
- Use datasets with missing values without cleaning
- Forget to train before predicting
- Use features not in training data for prediction

## Next Steps

1. ✅ Run `./setup.sh` to install dependencies
2. ✅ Run `./run.sh` to start the application
3. ✅ Upload sample_dataset.csv to test
4. ✅ Train the model
5. ✅ Make some predictions
6. ✅ Deploy to Render for public access

## Support

- Check README.md for detailed documentation
- Check DEPLOYMENT.md for deployment help
- Review code comments for technical details

---

Happy ML Training! 🐾
