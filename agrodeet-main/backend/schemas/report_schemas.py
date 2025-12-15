from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum

class ReportType(str, Enum):
    POST = "post"
    COMMENT = "comment"
    USER = "user"

class ReportStatus(str, Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"

class ReportBase(BaseModel):
    report_type: ReportType
    target_id: int
    reason: str
    description: Optional[str] = None

class ReportCreate(ReportBase):
    pass

class ReportUpdate(BaseModel):
    status: Optional[ReportStatus] = None
    admin_notes: Optional[str] = None

class ReportResponse(ReportBase):
    id: int
    reporter_id: int
    reporter_username: str
    status: ReportStatus = ReportStatus.PENDING
    admin_notes: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True