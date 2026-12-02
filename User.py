from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from Models import LinkStatus, UserPersonalInfo, StudentParentInfo, User, UserRole



class UserPersonalInfo(BaseModel):
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=255)
    phone_number: Optional[str] = Field(None, max_length=30)


class UserPersonalInfoCreate(UserPersonalInfo):
    pass


class UserPersonalInfoUpdate(UserPersonalInfo):
    pass


class UserPersonalInfoResponse(UserPersonalInfo):
    id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)



class StudentParentInfo(BaseModel):
    parent_name: str = Field(..., min_length=2, max_length=150)
    parent_email: Optional[EmailStr] = None
    parent_phone_number: Optional[str] = Field(None, max_length=30)


class StudentParentInfoCreate(StudentParentInfo):
    pass


class StudentParentInfoUpdate(BaseModel):
    parent_name: Optional[str] = Field(None, min_length=2, max_length=150)
    parent_email: Optional[EmailStr] = None
    parent_phone_number: Optional[str] = Field(None, max_length=30)


class StudentParentInfoResponse(StudentParentInfo):
    id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)



class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr


class UserCreate(User):
    hash_password: str = Field(..., min_length=8, max_length=128)
    role: UserRole = UserRole.STUDENT


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)


class UserAdminUpdate(UserUpdate):
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None


class UserResponse(User):
    id: int
    role: UserRole
    is_active: bool
    is_verified: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    personal_info: Optional[UserPersonalInfoResponse] = None
    parent_info: Optional[StudentParentInfoResponse] = None

    model_config = ConfigDict(from_attributes=True)



class BackupUserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class BackupUserResponse(BaseModel):
    id: int
    email: Optional[EmailStr] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class ParentStudentLinkCreate(BaseModel):
    invite_code: str = Field(..., min_length=4, max_length=10)
    relationship_type: str = Field(default="guardian", max_length=30)


class ParentStudentLinkUpdate(BaseModel):
    status: Optional[LinkStatus] = None
    can_view: Optional[bool] = None
    can_manage_billing: Optional[bool] = None


class ParentStudentLinkResponse(BaseModel):
    id: int
    parent_id: int
    student_id: int
    relationship_type: str
    invite_code: str
    status: LinkStatus
    can_view: bool
    can_manage_billing: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class NotificationResponse(BaseModel):
    id: int
    message: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationUpdate(BaseModel):
    is_read: bool


class UserActivityLogResponse(BaseModel):
    id: int
    activity: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)