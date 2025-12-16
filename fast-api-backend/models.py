from pydantic import BaseModel, EmailStr, Field

class StudentIn(BaseModel):
    full_name: str = Field(..., min_length=1)
    email: EmailStr
    phone: str
    course: str
    department: str
