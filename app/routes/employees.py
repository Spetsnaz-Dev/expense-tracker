from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.expense_service import ExpenseService

router = APIRouter(prefix="/api/employees", tags=["employees"])

@router.post("/{employee_id}/expenses")
def add_expense(
    employee_id: int,
    category_id: int,
    amount: float,
    currency: str,
    description: str,
    expense_date: str,
    db: Session = Depends(get_db)
):
    """Add a new expense in draft status"""
    try:
        result = ExpenseService.add_expense(
            db=db,
            employee_id=employee_id,
            category_id=category_id,
            amount=amount,
            currency=currency,
            description=description,
            expense_date=expense_date
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{employee_id}/expenses/{expense_id}")
def delete_expense(
    employee_id: int,
    expense_id: int,
    db: Session = Depends(get_db)
):
    """Delete an expense only if it's in draft status"""
    try:
        result = ExpenseService.delete_expense(db=db, expense_id=expense_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{employee_id}/expenses")
def get_expenses(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """Get all expenses for an employee"""
    try:
        result = ExpenseService.get_all_expenses(db=db, employee_id=employee_id)
        return {"expenses": result, "count": len(result)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
