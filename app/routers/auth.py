from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from ..schemas.auth import TokenPair, SignupRequest, SuperAdminSignupRequest, RefreshTokenRequest
from ..core.auth import get_db, get_current_user
from ..core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from ..models.user import User, UserRole
from ..models.company import Company

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenPair, summary="Login (Company/Tenant user)", description="Authenticate with email and password to receive access and refresh tokens.")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    access = create_access_token(subject=user.id, role=user.role.value, company_id=user.company_id)
    refresh = create_refresh_token(subject=user.id)
    return TokenPair(access_token=access, refresh_token=refresh)

@router.post("/signup", response_model=TokenPair, summary="Signup Company + Admin", description="Create a new company and its first Company Admin user.")
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    # Check if company or user exists
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    if db.query(Company).filter(Company.name == payload.company_name).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Company already exists")

    # Derive domain alias from company name
    alias = payload.company_name.lower().strip().replace(" ", "")

    company = Company(name=payload.company_name, domain_alias=alias)
    db.add(company)
    db.flush()

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        first_name=payload.owner_first_name,
        last_name=payload.owner_last_name,
        role=UserRole.companyadmin,
        company_id=company.id,
        is_active=True,
    )
    db.add(user)
    db.flush()  # get user.id

    company.owner_user_id = user.id

    db.commit()
    db.refresh(user)

    access = create_access_token(subject=user.id, role=user.role.value, company_id=user.company_id)
    refresh = create_refresh_token(subject=user.id)
    return TokenPair(access_token=access, refresh_token=refresh)

@router.get("/me")
def me(current: User = Depends(get_current_user)):
    return {
        "id": current.id,
        "email": current.email,
        "first_name": current.first_name,
        "last_name": current.last_name,
        "role": current.role.value,
        "company_id": current.company_id,
    }

@router.post("/refresh", response_model=TokenPair, summary="Refresh access token", description="Exchange a refresh token for a new access token (and a new refresh token).")
def refresh(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    # In MVP, we just issue new access using provided refresh token; validation done in decoder
    from ..core.security import decode_token
    token = payload.refresh_token
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid refresh token")
    user_id = int(payload.get("sub"))
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")
    access = create_access_token(subject=user.id, role=user.role.value, company_id=user.company_id)
    refresh = create_refresh_token(subject=user.id)
    return TokenPair(access_token=access, refresh_token=refresh)

@router.post("/superadmin/signup", response_model=TokenPair, summary="SuperAdmin signup", description="Create a SuperAdmin account (no company).")
def superadmin_signup(payload: SuperAdminSignupRequest, db: Session = Depends(get_db)):
    # Ensure no existing superadmin with same email
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        first_name=payload.first_name,
        last_name=payload.last_name,
        role=UserRole.superadmin,
        company_id=None,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access = create_access_token(subject=user.id, role=user.role.value, company_id=None)
    refresh = create_refresh_token(subject=user.id)
    return TokenPair(access_token=access, refresh_token=refresh)

@router.post("/superadmin/login", response_model=TokenPair, summary="SuperAdmin login", description="Authenticate as SuperAdmin to receive tokens.")
def superadmin_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username, User.role == UserRole.superadmin).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    access = create_access_token(subject=user.id, role=user.role.value, company_id=None)
    refresh = create_refresh_token(subject=user.id)
    return TokenPair(access_token=access, refresh_token=refresh)