from sqlalchemy.orm import Session
from app.models.models import (
    Expense, ReimbursementRequest, ReimbursementExpense, 
    User, DepartmentBudgetTracking
)
from datetime import datetime
import calendar

class ReimbursementService:
    
    @staticmethod
    def submit_reimbursement_request(db: Session, employee_id: int, expense_ids: list, month: str):
        """
        Submit a reimbursement request with multiple expenses
        Validates budget and changes expense status to 'submitted'
        month format: YYYY-MM
        """
        
        # Validate employee exists
        employee = db.query(User).filter(User.id == employee_id).first()
        if not employee:
            raise ValueError(f"Employee with id {employee_id} not found")
        
        if not employee.department_id:
            raise ValueError(f"Employee is not assigned to a department")
        
        # Validate all expenses belong to employee and are in draft status
        expenses = db.query(Expense).filter(Expense.id.in_(expense_ids)).all()
        
        if len(expenses) != len(expense_ids):
            raise ValueError("One or more expense ids not found")
        
        total_amount = 0
        for expense in expenses:
            if expense.employee_id != employee_id:
                raise ValueError(f"Expense {expense.id} does not belong to this employee")
            if expense.status != "draft":
                raise ValueError(f"Expense {expense.id} has status '{expense.status}'. Only draft expenses can be submitted.")
            total_amount += expense.amount
        
        # Check department budget for the month
        dept_budget = db.query(DepartmentBudgetTracking).filter(
            DepartmentBudgetTracking.department_id == employee.department_id,
            DepartmentBudgetTracking.month == month
        ).first()
        
        if not dept_budget:
            raise ValueError(f"No budget tracking found for department in month {month}")
        
        if total_amount > dept_budget.remaining_budget:
            raise ValueError(f"Total amount {total_amount} exceeds remaining budget {dept_budget.remaining_budget}")
        
        # Create reimbursement request
        reimbursement_request = ReimbursementRequest(
            employee_id=employee_id,
            department_id=employee.department_id,
            total_amount=total_amount,
            status="pending",
            requested_date=datetime.utcnow()
        )
        
        db.add(reimbursement_request)
        db.flush()  # Get the ID without committing yet
        
        # Link expenses to reimbursement request
        for expense in expenses:
            reimbursement_expense = ReimbursementExpense(
                reimbursement_id=reimbursement_request.id,
                expense_id=expense.id,
                status="included"
            )
            db.add(reimbursement_expense)
            
            # Update expense status to submitted
            expense.status = "submitted"
        
        db.commit()
        db.refresh(reimbursement_request)
        
        return {
            "id": reimbursement_request.id,
            "employee_id": reimbursement_request.employee_id,
            "department_id": reimbursement_request.department_id,
            "total_amount": reimbursement_request.total_amount,
            "status": reimbursement_request.status,
            "requested_date": reimbursement_request.requested_date.isoformat(),
            "message": f"Reimbursement request submitted with {len(expenses)} expenses"
        }
    
    @staticmethod
    def approve_request(db: Session, request_id: int, manager_id: int, approval_comments: str = None):
        """Approve a reimbursement request and decrement department budget"""
        
        # Validate manager exists
        manager = db.query(User).filter(User.id == manager_id).first()
        if not manager:
            raise ValueError(f"Manager with id {manager_id} not found")
        
        # Get reimbursement request
        request = db.query(ReimbursementRequest).filter(ReimbursementRequest.id == request_id).first()
        if not request:
            raise ValueError(f"Reimbursement request with id {request_id} not found")
        
        if request.status != "pending":
            raise ValueError(f"Cannot approve request with status '{request.status}'. Only pending requests can be approved.")
        
        # Verify manager is in same department
        if manager.department_id != request.department_id:
            raise ValueError(f"Manager is not in the same department as the employee")
        
        # Get current month's budget tracking
        current_month = datetime.utcnow().strftime("%Y-%m")
        dept_budget = db.query(DepartmentBudgetTracking).filter(
            DepartmentBudgetTracking.department_id == request.department_id,
            DepartmentBudgetTracking.month == current_month
        ).first()
        
        if not dept_budget:
            raise ValueError(f"No budget tracking found for department in current month")
        
        # Final budget validation
        if request.total_amount > dept_budget.remaining_budget:
            raise ValueError(f"Approval would exceed remaining budget. Amount: {request.total_amount}, Remaining: {dept_budget.remaining_budget}")
        
        # Update reimbursement request
        request.status = "approved"
        request.approved_by = manager_id
        request.approval_date = datetime.utcnow()
        
        # Update all linked expenses to "approved"
        reimbursement_expenses = db.query(ReimbursementExpense).filter(
            ReimbursementExpense.reimbursement_id == request_id
        ).all()
        
        for re in reimbursement_expenses:
            expense = db.query(Expense).filter(Expense.id == re.expense_id).first()
            expense.status = "approved"
        
        # Decrement department budget
        dept_budget.total_approved_amount += request.total_amount
        dept_budget.remaining_budget -= request.total_amount
        dept_budget.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(request)
        
        return {
            "id": request.id,
            "employee_id": request.employee_id,
            "total_amount": request.total_amount,
            "status": request.status,
            "approved_by": request.approved_by,
            "approval_date": request.approval_date.isoformat(),
            "message": "Reimbursement request approved successfully"
        }
    
    @staticmethod
    def reject_request(db: Session, request_id: int, manager_id: int, rejection_reason: str):
        """Reject a reimbursement request and revert expense status to draft"""
        
        # Validate manager exists
        manager = db.query(User).filter(User.id == manager_id).first()
        if not manager:
            raise ValueError(f"Manager with id {manager_id} not found")
        
        # Get reimbursement request
        request = db.query(ReimbursementRequest).filter(ReimbursementRequest.id == request_id).first()
        if not request:
            raise ValueError(f"Reimbursement request with id {request_id} not found")
        
        if request.status != "pending":
            raise ValueError(f"Cannot reject request with status '{request.status}'. Only pending requests can be rejected.")
        
        # Update reimbursement request
        request.status = "rejected"
        request.rejection_reason = rejection_reason
        request.approval_date = datetime.utcnow()
        
        # Revert all linked expenses back to "draft"
        reimbursement_expenses = db.query(ReimbursementExpense).filter(
            ReimbursementExpense.reimbursement_id == request_id
        ).all()
        
        for re in reimbursement_expenses:
            expense = db.query(Expense).filter(Expense.id == re.expense_id).first()
            expense.status = "draft"
        
        db.commit()
        db.refresh(request)
        
        return {
            "id": request.id,
            "employee_id": request.employee_id,
            "total_amount": request.total_amount,
            "status": request.status,
            "rejection_reason": request.rejection_reason,
            "message": "Reimbursement request rejected successfully"
        }
    
    @staticmethod
    def get_pending_requests(db: Session, manager_id: int):
        """Get all pending reimbursement requests for manager's department"""
        
        # Validate manager exists
        manager = db.query(User).filter(User.id == manager_id).first()
        if not manager:
            raise ValueError(f"Manager with id {manager_id} not found")
        
        # Get all pending requests for this department
        pending_requests = db.query(ReimbursementRequest).filter(
            ReimbursementRequest.department_id == manager.department_id,
            ReimbursementRequest.status == "pending"
        ).all()
        
        result = []
        for request in pending_requests:
            employee = db.query(User).filter(User.id == request.employee_id).first()
            result.append({
                "id": request.id,
                "employee_id": request.employee_id,
                "employee_name": employee.name,
                "total_amount": request.total_amount,
                "requested_date": request.requested_date.isoformat(),
                "status": request.status
            })
        
        return result
