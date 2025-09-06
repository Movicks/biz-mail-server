import random
import string
import re
from sqlalchemy.orm import Session
from ..models.user import User


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"^-+|-+$", "", value)
    return value


def generate_strong_password(length: int = 14) -> str:
    if length < 8:
        length = 8
    # Ensure at least one of each category
    categories = [
        random.choice(string.ascii_lowercase),
        random.choice(string.ascii_uppercase),
        random.choice(string.digits),
        random.choice("!@#$%^&*()-_=+[]{};:,.?/"),
    ]
    remaining = [
        random.choice(string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{};:,.?/")
        for _ in range(length - len(categories))
    ]
    pwd_list = categories + remaining
    random.shuffle(pwd_list)
    return "".join(pwd_list)


def generate_unique_business_email(db: Session, first_name: str, last_name: str, company_alias: str) -> str:
    base_local = f"{slugify(first_name).replace('-', '')}.{slugify(last_name).replace('-', '')}"
    domain = f"{company_alias}.com"
    email = f"{base_local}@{domain}"

    # Check uniqueness across users.email
    counter = 1
    while db.query(User).filter(User.email == email).first() is not None:
        email = f"{base_local}+{counter}@{domain}"
        counter += 1
    return email