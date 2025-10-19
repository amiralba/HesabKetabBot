"""
Database models for Transaction Manager
SQLAlchemy ORM with SQLite backend
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hesabketab.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    """User model - Amir and Targol"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    telegram_id = Column(Integer, unique=True, nullable=True)  # Optional: link to Telegram user
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="user")
    payments = relationship("Payment", back_populates="user")


class Transaction(Base):
    """Main transaction record"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String, nullable=False)  # 'n' (normal) or 'y' (installment)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String, nullable=False)
    
    # Card period tracking (10th to 10th)
    period_start = Column(DateTime, nullable=False)  # Statement date (10th)
    period_end = Column(DateTime, nullable=False)    # Due date (20th next month)
    
    # Installment specific fields
    is_installment = Column(Boolean, default=False)
    installment_months = Column(Integer, default=1)
    installment_start_date = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    installments = relationship("Installment", back_populates="transaction", cascade="all, delete-orphan")


class Installment(Base):
    """Individual installment entries (generated from transactions)"""
    __tablename__ = "installments"
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    month_number = Column(Integer, nullable=False)  # 1, 2, 3... (which installment)
    amount = Column(Float, nullable=False)
    due_date = Column(DateTime, nullable=False)
    is_paid = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    transaction = relationship("Transaction", back_populates="installments")


class Payment(Base):
    """Payment records (when someone pays back)"""
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="payments")


def init_db():
    """Initialize database and create tables"""
    Base.metadata.create_all(bind=engine)
    
    # Create initial users (Amir, Targol, and Baba)
    db = SessionLocal()
    try:
        # Check if users already exist
        amir = db.query(User).filter(User.name == "amir").first()
        targol = db.query(User).filter(User.name == "targol").first()
        baba = db.query(User).filter(User.name == "baba").first()
        
        if not amir:
            amir = User(name="amir")
            db.add(amir)
        
        if not targol:
            targol = User(name="targol")
            db.add(targol)
        
        if not baba:
            baba = User(name="baba")
            db.add(baba)
        
        db.commit()
        print("✅ Database initialized with users: Amir, Targol, and Baba")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
