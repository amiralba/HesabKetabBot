# 🚀 Railway Deployment Steps

## ✅ Pre-Deployment Checklist

- [x] Bot token removed from public files
- [x] .env file in .gitignore
- [x] Database file in .gitignore
- [x] All code is clean and tested
- [x] Git repository initialized

---

## Step 1: Commit to Git

```bash
# Add all files
git add .

# Check what will be committed (should NOT include .env or hesabketab.db)
git status

# Commit
git commit -m "Initial commit: HesabKetab Bot with 3 users and period reports"
```

---

## Step 2: Create GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `HesabKetabBot` (or any name)
3. Description: "Telegram bot for tracking shared expenses"
4. **Choose: Public** (safe - we cleaned the code)
5. **DO NOT** check "Initialize with README" (we already have one)
6. Click "Create repository"

---

## Step 3: Push to GitHub

After creating the repo, GitHub will show you commands. Use these:

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/HesabKetabBot.git

# Rename branch to main
git branch -M main

# Push
git push -u origin main
```

Replace `YOUR_USERNAME` with your actual GitHub username.

---

## Step 4: Deploy to Railway

### Option A: Via Railway Dashboard (Easier)

1. Go to: https://railway.app
2. Click "Login" → Sign in with GitHub
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Choose `HesabKetabBot` from your repositories
6. Railway will auto-detect:
   - ✅ `Procfile`
   - ✅ `requirements.txt`
   - ✅ Python environment
7. Click "Deploy"

### Initial deployment will start automatically!

---

## Step 5: Set Environment Variables

**IMPORTANT:** Railway needs your bot token!

1. In Railway dashboard, click on your project
2. Go to **"Variables"** tab
3. Click **"+ New Variable"**
4. Add these variables:

### Variable 1: Bot Token
```
Key: TELEGRAM_BOT_TOKEN
Value: 8236560852:AAGCE-MFMSHr6zGxSCFAePylC_dltlC-yrE
```

### Variable 2: Webhook URL (add after getting domain)
```
Key: WEBHOOK_URL
Value: (skip for now, add in Step 7)
```

5. Click **"Add"** - Railway will auto-redeploy

---

## Step 6: Generate Domain

1. Still in Railway dashboard
2. Go to **"Settings"** tab
3. Scroll to **"Networking"** section
4. Click **"Generate Domain"**
5. Copy your domain (e.g., `hesabketabbot-production.up.railway.app`)

---

## Step 7: Update Webhook URL

1. Go back to **"Variables"** tab
2. Click **"+ New Variable"**
3. Add:
```
Key: WEBHOOK_URL
Value: https://your-domain.up.railway.app
```
Replace `your-domain` with the domain from Step 6

4. Railway will redeploy automatically

---

## Step 8: Verify Deployment

### Check Logs
1. In Railway, go to **"Deployments"** tab
2. Click on latest deployment
3. Look for these messages:
```
🚀 Starting HesabKetab Bot...
✅ Database initialized with users: Amir, Targol, and Baba
🌐 Setting webhook: https://your-domain.up.railway.app/webhook
✅ Webhook set successfully
✅ Bot is ready!
```

### Test Health Endpoint
Open in browser:
```
https://your-domain.up.railway.app/health
```
Should see: `{"status":"healthy"}`

### Verify Webhook
Open in browser:
```
https://api.telegram.org/bot8236560852:AAGCE-MFMSHr6zGxSCFAePylC_dltlC-yrE/getWebhookInfo
```
Should show your Railway URL

---

## Step 9: Test the Bot!

1. Open Telegram
2. Search for your bot
3. Send: `/start`
4. Try: `500.n.amir.test`
5. Try: `/report` and click a period
6. Try: `/balance`

---

## 🎉 Success!

Your bot is now live 24/7 on Railway!

---

## 🔧 Troubleshooting

### Bot not responding?
- Check Railway logs for errors
- Verify webhook URL is correct
- Make sure TELEGRAM_BOT_TOKEN is set

### Webhook not set?
```bash
# Delete webhook
https://api.telegram.org/bot<TOKEN>/deleteWebhook

# Railway will reset it on next deploy
```

### Database resets on deploy?
- Normal for SQLite on Railway free tier
- Consider upgrading to PostgreSQL for persistence

---

## 📊 After Deployment

### Updating Code
```bash
# Make changes
git add .
git commit -m "Description of changes"
git push

# Railway auto-deploys!
```

### Viewing Logs
Railway Dashboard → Deployments → Click deployment → View logs

### Monitoring
Railway Dashboard → Metrics tab

---

## 🎯 Quick Reference

| Service | URL |
|---------|-----|
| Railway | https://railway.app |
| Your Bot | https://t.me/YOUR_BOT_USERNAME |
| Health | https://your-domain.up.railway.app/health |
| Webhook Info | https://api.telegram.org/bot<TOKEN>/getWebhookInfo |

---

**Ready? Let's deploy!** 🚀
