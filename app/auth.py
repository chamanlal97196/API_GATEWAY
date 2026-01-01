from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import ClientMT, ClientAccessEndpoint

def authenticate(api_key: str, db: Session) -> int:
    client = db.query(ClientMT).filter(
        ClientMT.api_key == api_key
    ).first()

    if not client:
        raise HTTPException(401, "Invalid API Key")

    return client.client_id


def authorize(client_id: int, path: str, db: Session):
    allowed = db.query(ClientAccessEndpoint).filter(
        ClientAccessEndpoint.client_id == client_id,
        ClientAccessEndpoint.endpoint == path
    ).first()

    if not allowed:
        raise HTTPException(403, "Endpoint not allowed")
