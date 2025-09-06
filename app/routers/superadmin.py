from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.auth import get_db, require_roles
from ..models.user import UserRole
from ..models.company import Company, CompanyStatus
from ..schemas.company import CompanyRead
from pydantic import BaseModel

class StatusResponse(BaseModel):
    status: str

router = APIRouter(prefix="/superadmin", tags=["superadmin"])

@router.get("/companies", response_model=list[CompanyRead], summary="List companies", description="List all companies (SuperAdmin only).")
def list_companies(db: Session = Depends(get_db), user=Depends(require_roles(UserRole.superadmin))):
    companies = db.query(Company).all()
    return companies

@router.patch("/companies/{company_id}/suspend", response_model=StatusResponse, summary="Suspend company", description="Suspend a company by ID (SuperAdmin only).")
def suspend_company(company_id: int, db: Session = Depends(get_db), user=Depends(require_roles(UserRole.superadmin))):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    company.status = CompanyStatus.suspended
    db.commit()
    return {"status": "suspended"}

@router.patch("/companies/{company_id}/activate", response_model=StatusResponse, summary="Activate company", description="Activate a company by ID (SuperAdmin only).")
def activate_company(company_id: int, db: Session = Depends(get_db), user=Depends(require_roles(UserRole.superadmin))):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    company.status = CompanyStatus.active
    db.commit()
    return {"status": "active"}

@router.delete("/companies/{company_id}", response_model=StatusResponse, summary="Delete company", description="Delete a company by ID (SuperAdmin only).")
def delete_company(company_id: int, db: Session = Depends(get_db), user=Depends(require_roles(UserRole.superadmin))):
    company = db.get(Company, company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    db.delete(company)
    db.commit()
    return {"status": "deleted"}