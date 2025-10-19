# 🎯 HesabKetab Bot

A Telegram bot for tracking shared expenses and payments between Amir, Targol, and Baba. Built with FastAPI, SQLAlchemy, and python-telegram-bot.

## 🚀 Features

- **Transaction Tracking**: Record expenses with simple dot-separated messages
- **Installment Support**: Track multi-month payments with custom start dates
- **Payment Recording**: Log when debts are paid back
- **Balance Reports**: See who owes whom at any time
- **Period-Based Reports**: Interactive period selection with payment totals
- **Period Tracking**: Manage expenses by card period (10th to 10th)
- **Real-time Reports**: Get instant balance, transaction, and installment reports
- **Multi-User Support**: Track expenses for Amir, Targol, and Baba

## 📝 Message Format

### Add a Transaction

**Normal Transaction:**
```
1000.n.amir.nahar
```
- `1000` = amount in TL
- `n` = normal (one-time)
- `amir` = who it's for (amir, targol, or baba)
- `nahar` = reason/description

**Installment Transaction:**
```
10000.y.targol.kafsh.6/2025.3
```
- `10000` = total amount
- `y` = yes, it's an installment
- `targol` = who it's for
- `kafsh` = reason
- `6/2025` = start month (June 2025)
- `3` = number of months

### Record a Payment

```
1000.paid
```
- Records that 1000 TL was paid back

## 🤖 Bot Commands

- `/start` - Welcome message and quick guide
- `/help` - Detailed help on message formats
- `/balance` - See current balance (who owes whom)
- `/report` - **NEW!** Interactive period selector - choose period and view detailed report with payment totals
- `/installments` - Check active installments
- `/periods` - See current card period expenses
- `/payments` - View recent payments

## 🛠️ Local Development

### Prerequisites

- Python 3.11+
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))

### Setup

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd HesabKetabBot
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
```

Edit `.env` and add your bot token:
```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

5. **Run locally (polling mode):**
```bash
python main.py
```

The bot will start in polling mode (no webhook needed for local testing).

## 🚂 Deploy to Railway

### Method 1: GitHub Integration (Recommended)

1. **Push to GitHub:**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo-url>
git push -u origin main
```

2. **Deploy on Railway:**
   - Go to [Railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will detect the `Procfile` and deploy automatically

3. **Set Environment Variables:**
   - In Railway dashboard, go to your project
   - Click "Variables" tab
   - Add:
     ```
        ```
   Key: TELEGRAM_BOT_TOKEN
   Value: your_actual_bot_token_here
   ```
     WEBHOOK_URL=https://your-app-name.up.railway.app
     ```
   - Replace `your-app-name` with your actual Railway domain

4. **Get Your Railway URL:**
   - In Railway dashboard, go to "Settings" → "Domains"
   - Copy your `.up.railway.app` domain
   - Update `WEBHOOK_URL` variable with this domain

5. **Redeploy:**
   - Railway will automatically redeploy with the new variables

### Method 2: Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
railway init

# Deploy
railway up

# Set variables
railway variables set TELEGRAM_BOT_TOKEN=your_token_here
railway variables set WEBHOOK_URL=https://your-app.up.railway.app
```

## 📊 Database Schema

### Users
- `id`: Primary key
- `name`: User name (amir/targol)
- `telegram_id`: Optional Telegram user ID
- `created_at`: Timestamp

### Transactions
- `id`: Primary key
- `amount`: Transaction amount
- `transaction_type`: 'n' or 'y'
- `user_id`: Foreign key to users
- `reason`: Description
- `period_start`, `period_end`: Card period dates
- `is_installment`: Boolean
- `installment_months`: Number of months
- `installment_start_date`: Start date for installments

### Installments
- `id`: Primary key
- `transaction_id`: Foreign key to transactions
- `month_number`: Which installment (1, 2, 3...)
- `amount`: Monthly amount
- `due_date`: When it's due
- `is_paid`: Payment status

### Payments
- `id`: Primary key
- `amount`: Payment amount
- `user_id`: Who paid
- `payment_date`: When they paid

## 🧪 Testing

### Test Message Examples

Send these to your bot:

```
# Normal transactions
500.n.amir.lunch
1200.n.targol.groceries
800.n.amir.taxi

# Installment transactions
10000.y.amir.laptop.1/2025.6
5000.y.targol.furniture.2/2025.3

# Payments
1000.paid
500.paid

# Check reports
/balance
/report
/installments
```

## 📁 Project Structure

```
HesabKetabBot/
├── main.py              # FastAPI app & webhook handler
├── bot.py               # Telegram bot logic
├── db.py                # Database models (SQLAlchemy)
├── parser.py            # Message parser
├── reports.py           # Report generators
├── requirements.txt     # Python dependencies
├── Procfile            # Railway deployment config
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore patterns
└── README.md           # This file
```

## 🔧 Troubleshooting

### Bot not responding
- Check if `TELEGRAM_BOT_TOKEN` is set correctly
- Verify webhook is set: `https://api.telegram.org/bot<TOKEN>/getWebhookInfo`

### Webhook not working
- Ensure `WEBHOOK_URL` includes `https://`
- Check Railway logs: `railway logs`
- Verify domain is accessible

### Database issues
- SQLite file will be created automatically
- On Railway, database persists in the deployment volume

## 🤝 Contributing

This is a private project for Amir and Targol, but feel free to fork and adapt for your own use!

## 📄 License

MIT License - feel free to use and modify!

## 👥 Users

- **Amir** - User 1
- **Targol** - User 2
- **Baba** - User 3 (Targol's father)

---

Built with ❤️ using FastAPI and python-telegram-bot
