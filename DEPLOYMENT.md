# Deploy to Render - Step by Step Guide 🚀

## Prerequisites
- GitHub account
- Render account (free tier available at https://render.com)

## Deployment Steps

### 1. Push Code to GitHub

```bash
cd /home/yuvrajsingh/Pictures/Animal_ML_Project
git init
git add .
git commit -m "Initial commit: Animal ML Prediction System"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Create Web Service on Render

1. Go to https://render.com and sign in
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure the service:

**Basic Settings:**
- **Name**: animal-ml-prediction (or your choice)
- **Region**: Choose closest to your users
- **Branch**: main
- **Root Directory**: leave blank
- **Runtime**: Python 3

**Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

**Instance Type:**
- Select "Free" tier (or paid for better performance)

### 3. Environment Variables (Optional)

No environment variables are required by default, but you can add:
- `PORT`: Automatically set by Render
- `PYTHON_VERSION`: 3.11.0 (from runtime.txt)

### 4. Deploy!

Click "Create Web Service" and wait for deployment to complete (usually 2-5 minutes).

### 5. Access Your Application

Once deployed, Render will provide a URL like:
```
https://animal-ml-prediction.onrender.com
```

## Important Notes

### Free Tier Limitations
- App spins down after 15 minutes of inactivity
- First request after spin-down may take 30-60 seconds
- 512 MB RAM limit
- 100 GB bandwidth/month

### Persistent Storage
⚠️ **Important**: Render's free tier uses ephemeral storage. This means:
- Uploaded datasets and trained models will be lost on restart
- For production, consider:
  - Upgrading to paid tier with persistent disk
  - Using external storage (AWS S3, Google Cloud Storage)
  - Or accept re-training after restarts

### Upgrading for Production

For better performance and persistence:
1. Upgrade to a paid instance type ($7/month starter)
2. Add a persistent disk for model storage
3. Consider using a managed database for metadata

## Troubleshooting

### Build Fails
- Check `requirements.txt` is properly formatted
- Ensure all dependencies are compatible
- View build logs in Render dashboard

### App Won't Start
- Check `Procfile` is correct
- Verify `gunicorn` is installed
- Check start command logs

### Out of Memory
- Reduce dataset size
- Use a paid tier with more RAM
- Optimize model (fewer estimators)

### Slow Performance
- Upgrade to paid tier
- Enable auto-scaling
- Optimize code and reduce dependencies

## Post-Deployment

### Testing Your Deployed App

1. Visit your Render URL
2. Upload the sample dataset (you'll need to upload it through the UI)
3. Train the model
4. Make predictions

### Monitoring

- View logs in Render dashboard
- Set up health checks (Render does this automatically)
- Monitor usage and performance

### Custom Domain (Optional)

1. Go to Settings in Render dashboard
2. Add custom domain
3. Configure DNS records as instructed
4. SSL certificate is automatically provisioned

## Cost Optimization

**Free Tier:**
- Perfect for demos and testing
- Handles low traffic well
 - Acceptable for portfolio projects

**Paid Tier ($7/month):**
- No spin-down
- 512 MB RAM
- Better for active use

**Pro Tier ($25/month):**
- 2 GB RAM
- Persistent disk
- Priority support

## Alternative Deployment Options

If Render doesn't work for you, consider:
- **Heroku**: Similar PaaS, easy deployment
- **Railway**: Modern platform with free tier
- **Google Cloud Run**: Pay per use
- **AWS Elastic Beanstalk**: More control
- **DigitalOcean App Platform**: Good balance

## Support

- Render Docs: https://render.com/docs
- Render Community: https://community.render.com
- GitHub Issues: Create issues in your repo

---

Happy Deploying! 🎉
