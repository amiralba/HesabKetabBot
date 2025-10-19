"""
Message parser for transaction messages
Handles: <amount>.<type>.<to_whom>.<reason>.<start_date>.<months>
"""
import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dateutil.relativedelta import relativedelta


class MessageParser:
    """Parse dot-separated transaction messages"""
    
    @staticmethod
    def get_current_card_period() -> tuple[datetime, datetime]:
        """
        Calculate current card period (10th to 10th of next month)
        Returns: (period_start, period_end)
        """
        now = datetime.now()
        
        # If we're before the 10th, period started last month
        if now.day < 10:
            period_start = datetime(now.year, now.month - 1 if now.month > 1 else 12, 10)
            if now.month == 1:
                period_start = period_start.replace(year=now.year - 1)
        else:
            period_start = datetime(now.year, now.month, 10)
        
        # Period ends on 20th of next month
        period_end = period_start + relativedelta(months=1, days=10)
        
        return period_start, period_end
    
    @staticmethod
    def parse_date(date_str: str) -> Optional[datetime]:
        """
        Parse date string in format: MM/YYYY or M/YYYY
        Example: 6/2025 → June 2025 (defaults to 10th)
        """
        if not date_str:
            return None
        
        try:
            # Split by /
            parts = date_str.split('/')
            if len(parts) != 2:
                return None
            
            month = int(parts[0])
            year = int(parts[1])
            
            # Return 10th of that month (card period start)
            return datetime(year, month, 10)
        except (ValueError, IndexError):
            return None
    
    @classmethod
    def parse_transaction(cls, message: str) -> Optional[Dict[str, Any]]:
        """
        Parse transaction message
        Format: <amount>.<type>.<to_whom>.<reason>.<start_date>.<months>
        
        Examples:
        - 1000.n.amir.nahar
        - 10000.y.amir.kafsh.6/2025.3
        - 500.n.targol.shopping
        
        Returns dict with parsed fields or None if invalid
        """
        parts = message.strip().split('.')
        
        if len(parts) < 4:
            return None
        
        try:
            amount = float(parts[0])
            trans_type = parts[1].lower()
            to_whom = parts[2].lower()
            reason = parts[3]
            
            # Validate type
            if trans_type not in ['n', 'y']:
                return None
            
            # Validate user
            if to_whom not in ['amir', 'targol', 'baba']:
                return None
            
            # Get current card period
            period_start, period_end = cls.get_current_card_period()
            
            # Parse installment details if type is 'y'
            is_installment = trans_type == 'y'
            installment_months = 1
            installment_start = None
            
            if is_installment:
                # Check for start_date (index 4)
                if len(parts) > 4 and parts[4]:
                    installment_start = cls.parse_date(parts[4])
                    if not installment_start:
                        installment_start = period_start
                else:
                    installment_start = period_start
                
                # Check for months (index 5)
                if len(parts) > 5 and parts[5]:
                    try:
                        installment_months = int(parts[5])
                    except ValueError:
                        installment_months = 1
            
            return {
                'amount': amount,
                'transaction_type': trans_type,
                'to_whom': to_whom,
                'reason': reason,
                'period_start': period_start,
                'period_end': period_end,
                'is_installment': is_installment,
                'installment_months': installment_months,
                'installment_start_date': installment_start
            }
        
        except (ValueError, IndexError) as e:
            print(f"❌ Parse error: {e}")
            return None
    
    @classmethod
    def parse_payment(cls, message: str) -> Optional[Dict[str, Any]]:
        """
        Parse payment message
        Format: <amount>.paid
        
        Example: 1000.paid
        
        Returns dict with amount or None if invalid
        """
        parts = message.strip().split('.')
        
        if len(parts) != 2 or parts[1].lower() != 'paid':
            return None
        
        try:
            amount = float(parts[0])
            return {
                'amount': amount,
                'payment_date': datetime.now()
            }
        except ValueError:
            return None
    
    @classmethod
    def is_valid_message(cls, message: str) -> bool:
        """Check if message is a valid transaction or payment format"""
        return cls.parse_transaction(message) is not None or cls.parse_payment(message) is not None


# Example usage for testing
if __name__ == "__main__":
    parser = MessageParser()
    
    # Test cases
    test_messages = [
        "1000.n.amir.nahar",
        "10000.y.amir.kafsh.6/2025.3",
        "500.n.targol.shopping",
        "1000.paid",
        "invalid message"
    ]
    
    for msg in test_messages:
        print(f"\n📝 Testing: {msg}")
        trans = parser.parse_transaction(msg)
        pay = parser.parse_payment(msg)
        
        if trans:
            print(f"✅ Transaction: {trans}")
        elif pay:
            print(f"💰 Payment: {pay}")
        else:
            print("❌ Invalid format")
