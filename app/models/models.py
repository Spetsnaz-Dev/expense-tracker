from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import enum

class Department(Base):
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    country = Column(String)
    budget_limit = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    users = relationship("User", back_populates="department")
    reimbursement_requests = relationship("ReimbursementRequest", back_populates="department")
    budget_tracking = relationship("DepartmentBudgetTracking", back_populates="department")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    role = Column(String)  # "employee" or "manager"
    department_id = Column(Integer, ForeignKey("departments.id"))
    is_active = Column(String, default="yes")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    department = relationship("Department", back_populates="users")
    expenses = relationship("Expense", back_populates="employee")
    reimbursement_requests = relationship("ReimbursementRequest", back_populates="employee", foreign_keys="[ReimbursementRequest.employee_id]")

class ExpenseCategory(Base):
    __tablename__ = "expense_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    category_name = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    expenses = relationship("Expense", back_populates="category")

class Expense(Base):
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("expense_categories.id"))
    amount = Column(Float)
    currency = Column(String, default="USD")
    description = Column(Text)
    expense_date = Column(String)  # Format: YYYY-MM-DD
    status = Column(String, default="draft")  # "draft", "submitted", "approved", "rejected"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employee = relationship("User", back_populates="expenses")
    category = relationship("ExpenseCategory", back_populates="expenses")
    reimbursement_expenses = relationship("ReimbursementExpense", back_populates="expense")

class ReimbursementRequest(Base):
    __tablename__ = "reimbursement_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("users.id"))
    department_id = Column(Integer, ForeignKey("departments.id"))
    total_amount = Column(Float)
    requested_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending")  # "pending", "approved", "rejected"
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approval_date = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employee = relationship("User", back_populates="reimbursement_requests", foreign_keys=[employee_id])
    department = relationship("Department", back_populates="reimbursement_requests")
    reimbursement_expenses = relationship("ReimbursementExpense", back_populates="reimbursement_request")

class ReimbursementExpense(Base):
    __tablename__ = "reimbursement_expenses"
    
    id = Column(Integer, primary_key=True, index=True)
    reimbursement_id = Column(Integer, ForeignKey("reimbursement_requests.id"))
    expense_id = Column(Integer, ForeignKey("expenses.id"))
    status = Column(String, default="included")  # "included", "excluded"
    
    reimbursement_request = relationship("ReimbursementRequest", back_populates="reimbursement_expenses")
    expense = relationship("Expense", back_populates="reimbursement_expenses")

class DepartmentBudgetTracking(Base):
    __tablename__ = "department_budget_tracking"
    
    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"))
    month = Column(String)  # Format: YYYY-MM
    total_approved_amount = Column(Float, default=0.0)
    remaining_budget = Column(Float)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    department = relationship("Department", back_populates="budget_tracking")
