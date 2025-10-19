"""
Telegram Bot Handler
Processes messages and commands
"""
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from datetime import datetime
from dateutil.relativedelta import relativedelta

from db import SessionLocal, User, Transaction, Installment, Payment
from parser import MessageParser
from reports import ReportGenerator


class TelegramBot:
    """Handle Telegram bot interactions"""
    
    def __init__(self, token: str):
        self.token = token
        self.application = Application.builder().token(token).build()
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Register command and message handlers"""
        # Commands
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("balance", self.balance_command))
        self.application.add_handler(CommandHandler("report", self.report_command))
        self.application.add_handler(CommandHandler("installments", self.installments_command))
        self.application.add_handler(CommandHandler("periods", self.periods_command))
        self.application.add_handler(CommandHandler("payments", self.payments_command))
        
        # Callback query handler for period selection
        self.application.add_handler(CallbackQueryHandler(self.handle_period_selection))
        
        # Text messages (for transactions and payments)
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_msg = """
🎉 **Welcome to HesabKetab Bot!**

I help Amir, Targol, and Baba track shared expenses and payments.

📝 **How to use:**

**Add a transaction:**
• Normal: `1000.n.amir.nahar` (1000 TL for Amir, reason: nahar)
• Installment: `10000.y.targol.kafsh.6/2025.3` (10000 TL, 3 months starting June 2025)
• For Baba: `500.n.baba.groceries`

**Record a payment:**
• `1000.paid` (someone paid 1000 TL back)

**Commands:**
• /balance - See who owes whom
• /report - View period-based reports (select period)
• /installments - Active installments
• /periods - Current card period report
• /payments - Recent payments
• /help - Show this help

Let's keep track! 💰
        """
        await update.message.reply_text(welcome_msg)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_msg = """
📚 **Message Format Guide**

**Transaction Format:**
`<amount>.<type>.<to_whom>.<reason>.<start_date>.<months>`

• **amount**: Number (e.g., 1000, 250.50)
• **type**: `n` = normal, `y` = installment
• **to_whom**: `amir`, `targol`, or `baba`
• **reason**: Any text (no dots)
• **start_date**: MM/YYYY (optional, defaults to current period)
• **months**: Number of months (optional, for installments)

**Examples:**
✅ `500.n.amir.lunch`
✅ `10000.y.targol.laptop.6/2025.6`
✅ `2500.y.baba.furniture..3` (starts current period, 3 months)

**Payment Format:**
`<amount>.paid`

**Example:**
✅ `1000.paid`

Need help? Just ask! 😊
        """
        await update.message.reply_text(help_msg)
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command"""
        db = SessionLocal()
        try:
            generator = ReportGenerator(db)
            report = generator.get_balance_report()
            await update.message.reply_text(report)
        finally:
            db.close()
    
    async def report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /report command - shows period selection"""
        db = SessionLocal()
        try:
            generator = ReportGenerator(db)
            periods = generator.get_available_periods()
            
            if not periods:
                await update.message.reply_text("📝 No periods with transactions found. Start adding transactions!")
                return
            
            # Create inline keyboard with period options
            keyboard = []
            for period_start, period_end in periods:
                period_label = f"{period_start.strftime('%d %b')} - {period_end.strftime('%d %b %Y')}"
                # Store period dates in callback data
                callback_data = f"period_{period_start.strftime('%Y%m%d')}_{period_end.strftime('%Y%m%d')}"
                keyboard.append([InlineKeyboardButton(period_label, callback_data=callback_data)])
            
            # Add current period button
            current_start, current_end = MessageParser.get_current_card_period()
            current_label = f"📅 Current Period ({current_start.strftime('%d %b')} - {current_end.strftime('%d %b')})"
            current_callback = f"period_{current_start.strftime('%Y%m%d')}_{current_end.strftime('%Y%m%d')}"
            keyboard.insert(0, [InlineKeyboardButton(current_label, callback_data=current_callback)])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                "📊 **Select a period to view report:**",
                reply_markup=reply_markup
            )
        finally:
            db.close()
    
    async def handle_period_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle period selection from inline keyboard"""
        query = update.callback_query
        await query.answer()
        
        # Parse callback data
        callback_data = query.data
        if not callback_data.startswith("period_"):
            return
        
        try:
            # Extract dates from callback data
            parts = callback_data.replace("period_", "").split("_")
            period_start = datetime.strptime(parts[0], "%Y%m%d")
            period_end = datetime.strptime(parts[1], "%Y%m%d")
            
            # Generate report for selected period
            db = SessionLocal()
            try:
                generator = ReportGenerator(db)
                report = generator.get_period_report(period_start, period_end)
                await query.edit_message_text(report)
            finally:
                db.close()
        except Exception as e:
            await query.edit_message_text(f"❌ Error generating report: {str(e)}")
    
    async def installments_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /installments command"""
        db = SessionLocal()
        try:
            generator = ReportGenerator(db)
            report = generator.get_installments_report()
            await update.message.reply_text(report)
        finally:
            db.close()
    
    async def periods_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /periods command"""
        db = SessionLocal()
        try:
            generator = ReportGenerator(db)
            report = generator.get_period_report()
            await update.message.reply_text(report)
        finally:
            db.close()
    
    async def payments_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /payments command"""
        db = SessionLocal()
        try:
            generator = ReportGenerator(db)
            report = generator.get_payments_report(limit=10)
            await update.message.reply_text(report)
        finally:
            db.close()
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages (transactions and payments)"""
        message_text = update.message.text.strip()
        
        # Try parsing as payment first
        payment_data = MessageParser.parse_payment(message_text)
        if payment_data:
            await self._process_payment(update, payment_data)
            return
        
        # Try parsing as transaction
        transaction_data = MessageParser.parse_transaction(message_text)
        if transaction_data:
            await self._process_transaction(update, transaction_data)
            return
        
        # Invalid format
        await update.message.reply_text(
            "❌ Invalid format. Use /help to see examples.\n\n"
            "Quick examples:\n"
            "• `1000.n.amir.lunch`\n"
            "• `10000.y.targol.laptop.6/2025.3`\n"
            "• `500.paid`"
        )
    
    async def _process_transaction(self, update: Update, data: dict):
        """Process and save a transaction"""
        db = SessionLocal()
        try:
            # Get user
            user = db.query(User).filter(User.name == data['to_whom']).first()
            if not user:
                await update.message.reply_text(f"❌ User '{data['to_whom']}' not found")
                return
            
            # Create transaction
            transaction = Transaction(
                amount=data['amount'],
                transaction_type=data['transaction_type'],
                user_id=user.id,
                reason=data['reason'],
                period_start=data['period_start'],
                period_end=data['period_end'],
                is_installment=data['is_installment'],
                installment_months=data['installment_months'],
                installment_start_date=data['installment_start_date']
            )
            
            db.add(transaction)
            db.commit()
            db.refresh(transaction)
            
            # If installment, create installment entries
            if data['is_installment']:
                monthly_amount = data['amount'] / data['installment_months']
                start_date = data['installment_start_date']
                
                for month in range(data['installment_months']):
                    due_date = start_date + relativedelta(months=month)
                    installment = Installment(
                        transaction_id=transaction.id,
                        month_number=month + 1,
                        amount=monthly_amount,
                        due_date=due_date
                    )
                    db.add(installment)
                
                db.commit()
            
            # Send confirmation
            confirm_msg = f"✅ **Transaction Added!**\n\n"
            confirm_msg += f"💰 Amount: {data['amount']:,.2f} TL\n"
            confirm_msg += f"👤 To: {data['to_whom'].title()}\n"
            confirm_msg += f"📝 Reason: {data['reason']}\n"
            
            if data['is_installment']:
                confirm_msg += f"💳 Installments: {data['installment_months']} months\n"
                confirm_msg += f"📅 Starting: {data['installment_start_date'].strftime('%b %Y')}\n"
                confirm_msg += f"💵 Monthly: {monthly_amount:,.2f} TL\n"
            
            await update.message.reply_text(confirm_msg)
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error saving transaction: {str(e)}")
            db.rollback()
        finally:
            db.close()
    
    async def _process_payment(self, update: Update, data: dict):
        """Process and save a payment"""
        db = SessionLocal()
        try:
            # For now, we'll need to track which user made the payment
            # This could be enhanced by linking Telegram user IDs
            # For simplicity, let's assume the person sending the message is making the payment
            
            # Get telegram user info
            telegram_user = update.message.from_user
            telegram_id = telegram_user.id
            
            # Try to find user by telegram_id
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            
            # If not found, default to asking (for now just use Amir)
            if not user:
                # TODO: Enhance this to properly identify the payer
                user = db.query(User).filter(User.name == "amir").first()
            
            payment = Payment(
                amount=data['amount'],
                user_id=user.id,
                payment_date=data['payment_date']
            )
            
            db.add(payment)
            db.commit()
            
            await update.message.reply_text(
                f"✅ **Payment Recorded!**\n\n"
                f"💵 Amount: {data['amount']:,.2f} TL\n"
                f"👤 By: {user.name.title()}\n"
                f"📅 Date: {data['payment_date'].strftime('%Y-%m-%d %H:%M')}"
            )
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error saving payment: {str(e)}")
            db.rollback()
        finally:
            db.close()
    
    def run_polling(self):
        """Run bot in polling mode (for local testing)"""
        print("🤖 Bot started in polling mode...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)
    
    def get_application(self):
        """Get application instance for webhook mode"""
        return self.application
