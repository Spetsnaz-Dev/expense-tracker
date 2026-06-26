from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.reimbursement_service import ReimbursementService

router = APIRouter(prefix="/api/managers", tags=["managers"])

@router.get("/{manager_id}/reimbursements/pending")
def get_pending_requests(
    manager_id: int,
    db: Session = Depends(get_db)
):
    """Get all pending reimbursement requests for manager's department"""
    try:
        result = ReimbursementService.get_pending_requests(db=db, manager_id=manager_id)
        return {"pending_requests": result, "count": len(result)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{manager_id}/reimbursements/{request_id}/approve")
def approve_request(
    manager_id: int,
    request_id: int,
    approval_comments: str = None,
    db: Session = Depends(get_db)
):
    """Approve a reimbursement request"""
    try:
        result = ReimbursementService.approve_request(
            db=db,
            request_id=request_id,
            manager_id=manager_id,
            approval_comments=approval_comments
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{manager_id}/reimbursements/{request_id}/reject")
def reject_request(
    manager_id: int,
    request_id: int,
    rejection_reason: str,
    db: Session = Depends(get_db)
):
    """Reject a reimbursement request"""
    try:
        result = ReimbursementService.reject_request(
            db=db,
            request_id=request_id,
            manager_id=manager_id,
            rejection_reason=rejection_reason
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
