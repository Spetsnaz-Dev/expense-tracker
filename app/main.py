from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, SessionLocal
from app.config import settings
from app.models.models import (
    Department, User, ExpenseCategory, Expense, 
    ReimbursementRequest, ReimbursementExpense, DepartmentBudgetTracking
)
from app.routes import employees, managers
from datetime import datetime

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app with settings
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="Expense management system with reimbursement workflow"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(employees.router)
app.include_router(managers.router)

def seed_database():
    """Populate database with initial seed data"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_dept = db.query(Department).first()
        if existing_dept:
            print("Database already seeded. Skipping seed data creation.")
            return
        
        print("Seeding database with initial data...")
        
        # 1. Create Departments
        dept_hq = Department(
            name="HQ USA",
            country="USA",
            budget_limit=5000.0
        )
        dept_eu = Department(
            name="EU Operations",
            country="Europe",
            budget_limit=3000.0
        )
        db.add(dept_hq)
        db.add(dept_eu)
        db.flush()
        
        # 2. Create Users (2 employees, 2 managers)
        emp1 = User(
            name="John Employee",
            email="john@company.com",
            role="employee",
            department_id=dept_hq.id
        )
        emp2 = User(
            name="Jane Employee",
            email="jane@company.com",
            role="employee",
            department_id=dept_eu.id
        )
        mgr1 = User(
            name="Mike Manager",
            email="mike@company.com",
            role="manager",
            department_id=dept_hq.id
        )
        mgr2 = User(
            name="Sara Manager",
            email="sara@company.com",
            role="manager",
            department_id=dept_eu.id
        )
        db.add_all([emp1, emp2, mgr1, mgr2])
        db.flush()
        
        # 3. Create Expense Categories
        cat_travel = ExpenseCategory(category_name="Travel")
        cat_meals = ExpenseCategory(category_name="Meals")
        cat_supplies = ExpenseCategory(category_name="Office Supplies")
        db.add_all([cat_travel, cat_meals, cat_supplies])
        db.flush()
        
        # 4. Create Sample Expenses (draft status)
        exp1 = Expense(
            employee_id=emp1.id,
            category_id=cat_travel.id,
            amount=250.00,
            currency="USD",
            description="Flight to NYC",
            expense_date="2024-06-15",
            status="draft"
        )
        exp2 = Expense(
            employee_id=emp1.id,
            category_id=cat_meals.id,
            amount=45.50,
            currency="USD",
            description="Team lunch",
            expense_date="2024-06-16",
            status="draft"
        )
        exp3 = Expense(
            employee_id=emp2.id,
            category_id=cat_travel.id,
            amount=300.00,
            currency="EUR",
            description="Train tickets Berlin",
            expense_date="2024-06-18",
            status="draft"
        )
        db.add_all([exp1, exp2, exp3])
        db.flush()
        
        # 5. Create Reimbursement Request (pending)
        reimb1 = ReimbursementRequest(
            employee_id=emp1.id,
            department_id=dept_hq.id,
            total_amount=295.50,
            status="pending",
            requested_date=datetime.utcnow()
        )
        db.add(reimb1)
        db.flush()
        
        # 6. Link expenses to reimbursement request
        rel1 = ReimbursementExpense(
            reimbursement_id=reimb1.id,
            expense_id=exp1.id,
            status="included"
        )
        rel2 = ReimbursementExpense(
            reimbursement_id=reimb1.id,
            expense_id=exp2.id,
            status="included"
        )
        db.add_all([rel1, rel2])
        
        # Update expenses to submitted status
        exp1.status = "submitted"
        exp2.status = "submitted"
        db.flush()
        
        # 7. Create second reimbursement request (pending)
        reimb2 = ReimbursementRequest(
            employee_id=emp2.id,
            department_id=dept_eu.id,
            total_amount=300.00,
            status="pending",
            requested_date=datetime.utcnow()
        )
        db.add(reimb2)
        db.flush()
        
        rel3 = ReimbursementExpense(
            reimbursement_id=reimb2.id,
            expense_id=exp3.id,
            status="included"
        )
        db.add(rel3)
        exp3.status = "submitted"
        db.flush()
        
        # 8. Create Department Budget Tracking for current month
        current_month = datetime.utcnow().strftime("%Y-%m")
        
        budget_hq = DepartmentBudgetTracking(
            department_id=dept_hq.id,
            month=current_month,
            total_approved_amount=0.0,
            remaining_budget=5000.0
        )
        budget_eu = DepartmentBudgetTracking(
            department_id=dept_eu.id,
            month=current_month,
            total_approved_amount=0.0,
            remaining_budget=3000.0
        )
        db.add_all([budget_hq, budget_eu])
        
        db.commit()
        print("✓ Seed data created successfully!")
        print(f"  - 2 Departments created")
        print(f"  - 4 Users created (2 employees, 2 managers)")
        print(f"  - 3 Expense Categories created")
        print(f"  - 3 Sample Expenses created (1 in draft, 2 submitted)")
        print(f"  - 2 Reimbursement Requests created (pending approval)")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

@app.on_event("startup")
def startup_event():
    """Initialize database and seed data on startup"""
    seed_database()

@app.get("/")
def read_root():
    """Root endpoint with API information"""
    return {
        "message": "Expense Service API is running",
        "version": settings.api_version,
        "environment": settings.environment,
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "environment": settings.environment}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development
    )
