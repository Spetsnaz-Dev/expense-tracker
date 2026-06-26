from sqlalchemy.orm import Session
from app.models.models import Expense, User
from datetime import datetime

class ExpenseService:
    
    @staticmethod
    def add_expense(db: Session, employee_id: int, category_id: int, amount: float, 
                    currency: str, description: str, expense_date: str):
        """Add a new expense in draft status"""
        
        # Validate employee exists
        employee = db.query(User).filter(User.id == employee_id).first()
        if not employee:
            raise ValueError(f"Employee with id {employee_id} not found")
        
        # Validate amount
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        
        # Create expense in draft status
        expense = Expense(
            employee_id=employee_id,
            category_id=category_id,
            amount=amount,
            currency=currency,
            description=description,
            expense_date=expense_date,
            status="draft"
        )
        
        db.add(expense)
        db.commit()
        db.refresh(expense)
        
        return {
            "id": expense.id,
            "employee_id": expense.employee_id,
            "category_id": expense.category_id,
            "category_name": expense.category.category_name,
            "amount": expense.amount,
            "currency": expense.currency,
            "description": expense.description,
            "expense_date": expense.expense_date,
            "status": expense.status,
            "created_at": expense.created_at.isoformat()
        }
    
    @staticmethod
    def delete_expense(db: Session, expense_id: int):
        """Delete an expense only if it's in draft status"""
        
        expense = db.query(Expense).filter(Expense.id == expense_id).first()
        if not expense:
            raise ValueError(f"Expense with id {expense_id} not found")
        
        if expense.status != "draft":
            raise ValueError(f"Cannot delete expense with status '{expense.status}'. Only draft expenses can be deleted.")
        
        db.delete(expense)
        db.commit()
        
        return {"message": f"Expense {expense_id} deleted successfully"}
    
    @staticmethod
    def get_all_expenses(db: Session, employee_id: int):
        """Get all expenses for an employee"""
        
        # Validate employee exists
        employee = db.query(User).filter(User.id == employee_id).first()
        if not employee:
            raise ValueError(f"Employee with id {employee_id} not found")
        
        expenses = db.query(Expense).filter(Expense.employee_id == employee_id).all()
        
        result = []
        for expense in expenses:
            result.append({
                "id": expense.id,
                "employee_id": expense.employee_id,
                "category_id": expense.category_id,
                "category_name": expense.category.category_name,
                "amount": expense.amount,
                "currency": expense.currency,
                "description": expense.description,
                "expense_date": expense.expense_date,
                "status": expense.status,
                "created_at": expense.created_at.isoformat()
            })
        
        return result
