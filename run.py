#!/usr/bin/env python3
"""
Startup script for HesabKetab Bot
Loads environment variables and starts the bot
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import and run main app
if __name__ == "__main__":
    # Check if token is set
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not set in .env file")
        print("Please copy .env.example to .env and add your bot token")
        exit(1)
    
    print("🚀 Starting HesabKetab Bot...")
    print(f"📱 Token: {token[:10]}...{token[-10:]}")
    
    webhook_url = os.getenv("WEBHOOK_URL", "")
    
    if webhook_url:
        print(f"🌐 Webhook mode: {webhook_url}")
        print("Starting FastAPI server...")
        import uvicorn
        from main import app
        port = int(os.getenv("PORT", 8000))
        uvicorn.run(app, host="0.0.0.0", port=port)
    else:
        print("🔄 Polling mode (local development)")
        from db import init_db
        from bot import TelegramBot
        
        # Initialize database
        init_db()
        
        # Start bot in polling mode
        bot = TelegramBot(token)
        bot.run_polling()
