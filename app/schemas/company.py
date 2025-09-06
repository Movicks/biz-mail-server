from pydantic import BaseModel

class CompanyCreate(BaseModel):
    name: str

class CompanyRead(BaseModel):
    id: int
    name: str
    domain_alias: str
    status: str

    class Config:
        from_attributes = True