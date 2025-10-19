"""
Report generation for balance, transactions, and installments
"""
from sqlalchemy.orm import Session
from datetime import datetime
from db import User, Transaction, Installment, Payment
from parser import MessageParser
from typing import Dict, List


class ReportGenerator:
    """Generate various reports for users"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_available_periods(self) -> List[tuple[datetime, datetime]]:
        """
        Get all unique periods that have transactions
        Returns list of (period_start, period_end) tuples, sorted newest first
        """
        periods = self.db.query(
            Transaction.period_start,
            Transaction.period_end
        ).distinct().order_by(Transaction.period_start.desc()).all()
        
        return periods
    
    def get_balance_report(self) -> str:
        """
        Generate balance report showing who owes whom
        Returns formatted text report
        """
        amir = self.db.query(User).filter(User.name == "amir").first()
        targol = self.db.query(User).filter(User.name == "targol").first()
        
        if not amir or not targol:
            return "❌ Users not found in database"
        
        # Calculate total expenses for each user
        amir_total = sum([t.amount for t in amir.transactions])
        targol_total = sum([t.amount for t in targol.transactions])
        
        # Calculate total payments
        amir_payments = sum([p.amount for p in amir.payments])
        targol_payments = sum([p.amount for p in targol.payments])
        
        # Net balance (what each person has spent minus what they've paid)
        amir_net = amir_total - amir_payments
        targol_net = targol_total - targol_payments
        
        # Who owes whom?
        total_spent = amir_total + targol_total
        each_should_pay = total_spent / 2
        
        amir_balance = amir_total - each_should_pay
        targol_balance = targol_total - each_should_pay
        
        report = "💰 **BALANCE REPORT**\n"
        report += "=" * 40 + "\n\n"
        
        report += f"👤 **Amir**\n"
        report += f"   Total Spent: {amir_total:,.2f} TL\n"
        report += f"   Total Paid: {amir_payments:,.2f} TL\n"
        report += f"   Net: {amir_net:,.2f} TL\n\n"
        
        report += f"👤 **Targol**\n"
        report += f"   Total Spent: {targol_total:,.2f} TL\n"
        report += f"   Total Paid: {targol_payments:,.2f} TL\n"
        report += f"   Net: {targol_net:,.2f} TL\n\n"
        
        report += "📊 **Summary**\n"
        report += f"   Total Expenses: {total_spent:,.2f} TL\n"
        report += f"   Each Should Pay: {each_should_pay:,.2f} TL\n\n"
        
        if abs(amir_balance) < 0.01:  # Essentially zero
            report += "✅ **All balanced!**\n"
        elif amir_balance > 0:
            report += f"➡️ **Targol owes Amir: {abs(amir_balance):,.2f} TL**\n"
        else:
            report += f"➡️ **Amir owes Targol: {abs(amir_balance):,.2f} TL**\n"
        
        return report
    
    def get_transactions_report(self, limit: int = 10) -> str:
        """
        Get recent transactions
        Returns formatted text report
        """
        transactions = self.db.query(Transaction).order_by(
            Transaction.created_at.desc()
        ).limit(limit).all()
        
        if not transactions:
            return "📝 No transactions found"
        
        report = f"📝 **RECENT TRANSACTIONS** (Last {limit})\n"
        report += "=" * 40 + "\n\n"
        
        for t in transactions:
            trans_type = "💳 Installment" if t.is_installment else "💵 Normal"
            report += f"{trans_type}\n"
            report += f"   Amount: {t.amount:,.2f} TL\n"
            report += f"   To: {t.user.name.title()}\n"
            report += f"   Reason: {t.reason}\n"
            
            if t.is_installment:
                report += f"   Months: {t.installment_months}\n"
                report += f"   Start: {t.installment_start_date.strftime('%b %Y')}\n"
            
            report += f"   Date: {t.created_at.strftime('%Y-%m-%d %H:%M')}\n"
            report += "\n"
        
        return report
    
    def get_installments_report(self) -> str:
        """
        Get all active installments with their status
        Returns formatted text report
        """
        # Get all installments that are not yet paid
        installments = self.db.query(Installment).filter(
            Installment.is_paid == False
        ).order_by(Installment.due_date.asc()).all()
        
        if not installments:
            return "✅ No active installments"
        
        report = "💳 **ACTIVE INSTALLMENTS**\n"
        report += "=" * 40 + "\n\n"
        
        # Group by transaction
        grouped = {}
        for inst in installments:
            trans_id = inst.transaction_id
            if trans_id not in grouped:
                grouped[trans_id] = []
            grouped[trans_id].append(inst)
        
        for trans_id, insts in grouped.items():
            trans = insts[0].transaction
            total_months = trans.installment_months
            paid_count = self.db.query(Installment).filter(
                Installment.transaction_id == trans_id,
                Installment.is_paid == True
            ).count()
            
            report += f"🏷️ **{trans.reason.title()}**\n"
            report += f"   Total: {trans.amount:,.2f} TL\n"
            report += f"   To: {trans.user.name.title()}\n"
            report += f"   Progress: {paid_count}/{total_months} paid\n"
            report += f"   Monthly: {trans.amount/total_months:,.2f} TL\n\n"
            
            report += "   Remaining:\n"
            for inst in sorted(insts, key=lambda x: x.month_number):
                report += f"      • Month {inst.month_number}: {inst.amount:,.2f} TL (Due: {inst.due_date.strftime('%b %Y')})\n"
            
            report += "\n"
        
        return report
    
    def get_period_report(self, period_start: datetime = None, period_end: datetime = None) -> str:
        """
        Get report for a specific card period (10th to 10th)
        If no period provided, uses current period
        Returns formatted text report with payment sum
        """
        if period_start is None or period_end is None:
            period_start, period_end = MessageParser.get_current_card_period()
        
        # Get transactions in this period
        transactions = self.db.query(Transaction).filter(
            Transaction.period_start == period_start
        ).all()
        
        # Get payments in this period (by payment_date)
        payments = self.db.query(Payment).filter(
            Payment.payment_date >= period_start,
            Payment.payment_date <= period_end
        ).all()
        
        report = f"📅 **PERIOD REPORT**\n"
        report += f"Period: {period_start.strftime('%d %b %Y')} - {period_end.strftime('%d %b %Y')}\n"
        report += f"Payment Due: {period_end.strftime('%d %b %Y')}\n"
        report += "=" * 40 + "\n\n"
        
        if not transactions and not payments:
            report += "No transactions or payments in this period\n"
            return report
        
        # Group transactions by user
        user_totals = {}
        user_transactions = {}
        
        for t in transactions:
            user_name = t.user.name
            if user_name not in user_totals:
                user_totals[user_name] = 0
                user_transactions[user_name] = []
            user_totals[user_name] += t.amount
            user_transactions[user_name].append(t)
        
        # Show expenses by user
        report += "💰 **EXPENSES**\n\n"
        total_expenses = 0
        for user_name in sorted(user_totals.keys()):
            total = user_totals[user_name]
            trans = user_transactions[user_name]
            total_expenses += total
            report += f"👤 **{user_name.title()}**: {total:,.2f} TL ({len(trans)} transactions)\n"
            for t in trans:
                report += f"   • {t.reason}: {t.amount:,.2f} TL\n"
            report += "\n"
        
        report += f"� **Total Expenses**: {total_expenses:,.2f} TL\n\n"
        
        # Show payments
        if payments:
            report += "💵 **PAYMENTS**\n\n"
            payment_totals = {}
            for p in payments:
                user_name = p.user.name
                if user_name not in payment_totals:
                    payment_totals[user_name] = 0
                payment_totals[user_name] += p.amount
            
            total_payments = 0
            for user_name in sorted(payment_totals.keys()):
                total = payment_totals[user_name]
                total_payments += total
                report += f"👤 **{user_name.title()}**: {total:,.2f} TL\n"
            
            report += f"\n� **Total Payments**: {total_payments:,.2f} TL\n"
        else:
            report += "💵 **PAYMENTS**: None recorded\n"
        
        return report
    
    def get_payments_report(self, limit: int = 10) -> str:
        """
        Get recent payments
        Returns formatted text report
        """
        payments = self.db.query(Payment).order_by(
            Payment.payment_date.desc()
        ).limit(limit).all()
        
        if not payments:
            return "💰 No payments recorded yet"
        
        report = f"💰 **RECENT PAYMENTS** (Last {limit})\n"
        report += "=" * 40 + "\n\n"
        
        for p in payments:
            report += f"💵 {p.amount:,.2f} TL\n"
            report += f"   By: {p.user.name.title()}\n"
            report += f"   Date: {p.payment_date.strftime('%Y-%m-%d %H:%M')}\n\n"
        
        return report
