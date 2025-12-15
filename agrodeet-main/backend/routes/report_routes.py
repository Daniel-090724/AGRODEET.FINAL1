from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from schemas.report_schemas import ReportCreate, ReportUpdate, ReportResponse
import services.report_service as report_service
import services.auth_service as auth_service

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.post("/", response_model=ReportResponse)
def create_report(
    report_data: ReportCreate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Create a new report
    """
    return report_service.ReportService.create_report(current_user['id'], report_data)

@router.get("/", response_model=List[ReportResponse])
def get_all_reports(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = Query(None),
    report_type: Optional[str] = Query(None),
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get all reports (admin only)
    """
    if not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can view all reports"
        )
    
    return report_service.ReportService.get_all_reports(skip, limit, status, report_type)

@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get report by ID
    """
    report = report_service.ReportService.get_report_by_id(report_id)
    
    # Check if user is admin or the reporter
    if not current_user['is_admin'] and report['reporter_id'] != current_user['id']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this report"
        )
    
    return report

@router.put("/{report_id}", response_model=ReportResponse)
def update_report(
    report_id: int,
    report_data: ReportUpdate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Update a report (admin only)
    """
    if not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can update reports"
        )
    
    return report_service.ReportService.update_report(report_id, current_user['id'], report_data)

@router.get("/my-reports", response_model=List[ReportResponse])
def get_my_reports(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get reports created by current user
    """
    return report_service.ReportService.get_reports_by_reporter(current_user['id'], skip, limit)