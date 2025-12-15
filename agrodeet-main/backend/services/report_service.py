from fastapi import HTTPException, status
from schemas.report_schemas import ReportCreate, ReportUpdate
from database import execute_query

class ReportService:
    
    @staticmethod
    def create_report(reporter_id: int, report_data: ReportCreate):
        # Check if target exists based on report type
        if report_data.report_type == "post":
            target = execute_query(
                "SELECT id FROM posts WHERE id = %s",
                (report_data.target_id,),
                fetch_one=True
            )
        elif report_data.report_type == "comment":
            target = execute_query(
                "SELECT id FROM comments WHERE id = %s",
                (report_data.target_id,),
                fetch_one=True
            )
        else:  # user
            target = execute_query(
                "SELECT id FROM users WHERE id = %s",
                (report_data.target_id,),
                fetch_one=True
            )
        
        if not target:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target not found"
            )
        
        # Create report
        execute_query(
            """
            INSERT INTO reports (reporter_id, report_type, target_id, reason, description, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """,
            (reporter_id, report_data.report_type.value, report_data.target_id, 
             report_data.reason, report_data.description)
        )
        
        report_id = execute_query(
            "SELECT LAST_INSERT_ID() as id",
            fetch_one=True
        )['id']
        
        return ReportService.get_report_by_id(report_id)
    
    @staticmethod
    def get_report_by_id(report_id: int):
        report = execute_query(
            """
            SELECT r.*, u.username as reporter_username
            FROM reports r
            JOIN users u ON r.reporter_id = u.id
            WHERE r.id = %s
            """,
            (report_id,),
            fetch_one=True
        )
        
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )
        
        return report
    
    @staticmethod
    def get_all_reports(skip: int = 0, limit: int = 100, 
                        status: str = None, report_type: str = None):
        query = """
            SELECT r.*, u.username as reporter_username
            FROM reports r
            JOIN users u ON r.reporter_id = u.id
            WHERE 1=1
        """
        params = []
        
        if status:
            query += " AND r.status = %s"
            params.append(status)
        
        if report_type:
            query += " AND r.report_type = %s"
            params.append(report_type)
        
        query += " ORDER BY r.created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, skip])
        
        reports = execute_query(query, tuple(params), fetch_all=True)
        return reports
    
    @staticmethod
    def update_report(report_id: int, admin_id: int, report_data: ReportUpdate):
        # Check if user is admin
        admin = execute_query(
            "SELECT is_admin FROM users WHERE id = %s",
            (admin_id,),
            fetch_one=True
        )
        
        if not admin or not admin['is_admin']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only administrators can update reports"
            )
        
        # Build update query
        update_fields = []
        params = []
        
        if report_data.status:
            update_fields.append("status = %s")
            params.append(report_data.status.value)
        
        if report_data.admin_notes is not None:
            update_fields.append("admin_notes = %s")
            params.append(report_data.admin_notes)
        
        if update_fields:
            params.append(report_id)
            execute_query(
                f"""
                UPDATE reports 
                SET {', '.join(update_fields)}
                WHERE id = %s
                """,
                params
            )
        
        return ReportService.get_report_by_id(report_id)
    
    @staticmethod
    def get_reports_by_reporter(reporter_id: int, skip: int = 0, limit: int = 100):
        reports = execute_query(
            """
            SELECT r.*, u.username as reporter_username
            FROM reports r
            JOIN users u ON r.reporter_id = u.id
            WHERE r.reporter_id = %s
            ORDER BY r.created_at DESC
            LIMIT %s OFFSET %s
            """,
            (reporter_id, limit, skip),
            fetch_all=True
        )
        return reports