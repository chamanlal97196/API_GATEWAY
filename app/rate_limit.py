from datetime import datetime, timedelta, date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models import UsersAccessClientWise, ClientRequestLog

def check_limits(client_id: int, db: Session):
    usage = db.query(UsersAccessClientWise).filter_by(
        client_id=client_id
    ).first()

    if not usage:
        raise HTTPException(403, "No usage policy found")

    # ---- DAILY QUOTA ----
    if usage.current_date != date.today():
        usage.current_access = 0
        usage.current_date = date.today()

    if usage.current_access >= usage.total_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily quota exceeded"
        )

    # ---- PER-MINUTE RATE LIMIT ----
    one_minute_ago = datetime.utcnow() - timedelta(minutes=1)

    request_count = db.query(ClientRequestLog).filter(
        ClientRequestLog.client_id == client_id,
        ClientRequestLog.request_time >= one_minute_ago
    ).count()

    if request_count >= usage.rate_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded (per minute)"
        )

    # ---- RECORD REQUEST ----
    db.add(ClientRequestLog(client_id=client_id))
    usage.current_access += 1

    db.commit()
