"""
FastAPI application with Telegram webhook
"""
import os
from fastapi import FastAPI, Request, Response
from telegram import Update
from contextlib import asynccontextmanager

from db import init_db
from bot import TelegramBot

# Get environment variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")
PORT = int(os.getenv("PORT", 8000))

# Initialize bot
bot = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global bot
    
    # Startup
    print("🚀 Starting HesabKetab Bot...")
    
    # Initialize database
    init_db()
    
    # Initialize bot
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable not set!")
    
    bot = TelegramBot(TELEGRAM_TOKEN)
    
    # Initialize the application
    await bot.get_application().initialize()
    await bot.get_application().start()
    
    # Set webhook if URL provided
    if WEBHOOK_URL:
        webhook_path = f"{WEBHOOK_URL}/webhook"
        print(f"🌐 Setting webhook: {webhook_path}")
        await bot.get_application().bot.set_webhook(url=webhook_path)
        print("✅ Webhook set successfully")
    else:
        print("⚠️ No WEBHOOK_URL provided - running in development mode")
    
    print("✅ Bot is ready!")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down bot...")
    await bot.get_application().stop()
    await bot.get_application().shutdown()


# Create FastAPI app
app = FastAPI(
    title="HesabKetab Telegram Bot",
    description="Transaction Manager for Amir and Targol",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "app": "HesabKetab Bot",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check for Railway"""
    return {"status": "healthy"}


@app.post("/webhook")
async def webhook(request: Request):
    """Handle incoming Telegram webhook updates"""
    try:
        # Get JSON data
        data = await request.json()
        
        # Create Update object
        update = Update.de_json(data, bot.get_application().bot)
        
        # Process update
        await bot.get_application().process_update(update)
        
        return Response(status_code=200)
    
    except Exception as e:
        print(f"❌ Webhook error: {e}")
        return Response(status_code=500)


if __name__ == "__main__":
    import uvicorn
    
    # For local development (no webhook)
    if not WEBHOOK_URL:
        print("🔄 Running in polling mode for local development...")
        init_db()
        bot = TelegramBot(TELEGRAM_TOKEN)
        bot.run_polling()
    else:
        # Run with uvicorn for webhook mode
        uvicorn.run(app, host="0.0.0.0", port=PORT)
