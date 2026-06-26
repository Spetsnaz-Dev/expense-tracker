# Expense Service Backend - Implementation Summary

## 🚀 Project Status: RUNNING

The FastAPI backend is live at `http://localhost:8000`

### ✅ What's Implemented

1. **Database Setup**
   - SQLite database with 7 tables
   - SQLAlchemy ORM models with proper relationships
   - Automatic database initialization on startup

2. **Models Created**
   - Department (with budget tracking)
   - User (employees and managers)
   - ExpenseCategory
   - Expense (with draft/submitted/approved status)
   - ReimbursementRequest (with pending/approved/rejected status)
   - ReimbursementExpense (junction table)
   - DepartmentBudgetTracking (monthly budget tracking)

3. **Services Implemented**
   - **ExpenseService**: Add, delete, and list expenses
   - **ReimbursementService**: Submit, approve, and reject reimbursement requests with budget validation

4. **API Endpoints**
   - **Employee Endpoints**:
     - `POST /api/employees/{employee_id}/expenses` - Add new expense (draft)
     - `DELETE /api/employees/{employee_id}/expenses/{expense_id}` - Delete draft expense
     - `GET /api/employees/{employee_id}/expenses` - List all expenses
   
   - **Manager Endpoints**:
     - `GET /api/managers/{manager_id}/reimbursements/pending` - View pending requests
     - `POST /api/managers/{manager_id}/reimbursements/{request_id}/approve` - Approve request
     - `POST /api/managers/{manager_id}/reimbursements/{request_id}/reject` - Reject request

5. **Seed Data Pre-populated**
   - 2 Departments: "HQ USA" ($5000 budget), "EU Operations" (€3000 budget)
   - 4 Users: 2 employees (John, Jane), 2 managers (Mike, Sara)
   - 3 Expense Categories: Travel, Meals, Office Supplies
   - 3 Sample Expenses: 1 in draft, 2 submitted/linked to reimbursement requests
   - 2 Reimbursement Requests: Pending approval with linked expenses

---

## 📝 Testing the API

### Access Interactive API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Test Workflow Examples

#### 1. **Employee: Add an Expense (Draft)**
```
POST /api/employees/1/expenses?category_id=1&amount=150.00&currency=USD&description=Hotel&expense_date=2024-06-25
```
Response: Expense created with status "draft"

#### 2. **Employee: List All Expenses**
```
GET /api/employees/1/expenses
```
Response: All expenses for employee 1 (includes the newly created one)

#### 3. **Employee: Delete Draft Expense**
```
DELETE /api/employees/1/expenses/{expense_id}
```
Response: Expense deleted successfully
(Only works if status is "draft")

#### 4. **Manager: View Pending Requests**
```
GET /api/managers/3/reimbursements/pending
```
Response: Shows 1 pending reimbursement request from John ($295.50)

#### 5. **Manager: Approve Reimbursement Request**
```
POST /api/managers/3/reimbursements/1/approve?approval_comments=Approved
```
Response: Request approved, expenses marked as "approved", budget decremented

#### 6. **Manager: Reject Reimbursement Request**
```
POST /api/managers/3/reimbursements/2/reject?rejection_reason=Needs documentation
```
Response: Request rejected, expenses reverted to "draft"

---

## 🗄️ Database Schema (SQLite)

- **departments**: id, name, country, budget_limit, created_at
- **users**: id, name, email, role, department_id, is_active, created_at
- **expense_categories**: id, category_name, created_at
- **expenses**: id, employee_id, category_id, amount, currency, description, expense_date, status, created_at, updated_at
- **reimbursement_requests**: id, employee_id, department_id, total_amount, status, approved_by, approval_date, rejection_reason, created_at, updated_at
- **reimbursement_expenses**: id, reimbursement_id, expense_id, status
- **department_budget_tracking**: id, department_id, month, total_approved_amount, remaining_budget, updated_at

---

## 📂 Project Structure

```
expense-service/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app, seed data
│   ├── database.py             # SQLAlchemy setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py           # All 7 ORM models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── expense_service.py  # Expense CRUD logic
│   │   └── reimbursement_service.py  # Approval & budget logic
│   └── routes/
│       ├── __init__.py
│       ├── employees.py        # Employee endpoints
│       └── managers.py         # Manager endpoints
├── requirements.txt
└── expense_service.db          # SQLite database (auto-created)
```

---

## 🔄 Business Logic Implemented

### Expense Workflow
1. Employee creates expense → status = "draft"
2. Employee can edit/delete only if "draft"
3. Expenses bundled into reimbursement request → status = "submitted"
4. Manager approves/rejects request

### Budget Validation
- Cannot submit reimbursement if total > remaining_budget
- Cannot approve if amount exceeds department budget
- Budget decrements on approval

### Status Transitions
- **Expense**: draft → submitted → approved (or reverted to draft if rejected)
- **ReimbursementRequest**: pending → approved (or rejected)

---

## 🛠️ Tech Stack

- **Framework**: FastAPI
- **Web Server**: Uvicorn
- **Database**: SQLite with SQLAlchemy ORM
- **Python Version**: 3.12

---

## 📌 Notes

- No Pydantic validation schemas (manual validation in services)
- No user authentication (demo assumes trusted environment)
- No notifications (can be added in future phases)
- Budget tracking is monthly (resets per month)
- Single-level approval (department manager only)

---

## 🧪 Ready for Testing!

The API is fully functional and populated with seed data. Use the interactive Swagger UI at **http://localhost:8000/docs** to test all endpoints.
