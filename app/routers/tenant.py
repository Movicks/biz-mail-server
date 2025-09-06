from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.auth import get_db, require_roles, require_same_company_or_superadmin, get_current_user
from ..models.user import User, UserRole
from ..models.company import Company
from ..schemas.user import UserRead
from ..schemas.company import CompanyRead
from ..core.security import get_password_hash
from ..core.utils import generate_unique_business_email, generate_strong_password, slugify
from pydantic import BaseModel

class StatusResponse(BaseModel):
    status: str

router = APIRouter(prefix="/tenant", tags=["tenant"])

@router.get("/me/company", response_model=CompanyRead, summary="My company", description="Retrieve details of the authenticated company admin's company.")
def get_my_company(db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.companyadmin))):
    company = db.get(Company, user.company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

@router.get("/employees", response_model=list[UserRead], summary="List employees", description="List employees for your company (SuperAdmin can view all).")
def list_employees(db: Session = Depends(get_db), user: User = Depends(require_same_company_or_superadmin)):
    q = db.query(User).filter(User.role == UserRole.employee)
    if user.role != UserRole.superadmin:
        q = q.filter(User.company_id == user.company_id)
    return q.all()

@router.post("/employees", response_model=UserRead, summary="Create employee", description="Create a new employee with auto-generated business email and strong password. Provide first_name and last_name as query parameters.")
def create_employee(first_name: str, last_name: str, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.companyadmin))):
    company = db.get(Company, user.company_id)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    business_email = generate_unique_business_email(db, first_name, last_name, company_alias=company.domain_alias)
    mailbox_password_plain = generate_strong_password()

    new_user = User(
        email=business_email,
        hashed_password=get_password_hash(mailbox_password_plain),
        first_name=first_name,
        last_name=last_name,
        role=UserRole.employee,
        company_id=company.id,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return UserRead.model_validate(new_user)

@router.delete("/employees/{user_id}", response_model=StatusResponse, summary="Delete employee", description="Delete an employee from your company by user ID.")
def delete_employee(user_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.companyadmin))):
    target = db.get(User, user_id)
    if not target or target.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="Employee not found")
    db.delete(target)
    db.commit()
    return {"status": "deleted"}