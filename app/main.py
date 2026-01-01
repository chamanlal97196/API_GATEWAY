from asyncio.log import logger

from fastapi import FastAPI, HTTPException,Request, Depends, status
from sqlalchemy.orm import Session
import httpx

from app.database import SessionLocal, engine
from app.models import Base

from app.auth import authenticate, authorize
from app.rate_limit import check_limits
BACKEND_URL = "https://jsonplaceholder.typicode.com"

app = FastAPI(title="FastAPI API Gateway")

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def gateway(
    path: str,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        # ---- API Key ----
        api_key = request.headers.get("x-api-key")
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="API key missing"
            )

        # ---- Auth ----
        client_id = authenticate(api_key, db)
        authorize(client_id, f"/{path}", db)

        # ---- Rate limit ----
        check_limits(client_id, db)

        # ---- Proxy request ----
        url = f"{BACKEND_URL}/{path}"

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.request(
                method=request.method,
                url=url,
                params=request.query_params,
                json=await request.json()
                if request.method in ["POST", "PUT", "PATCH"]
                else None
            )

        return response.json()

    # ✅ THIS IS THE MOST IMPORTANT LINE
    except HTTPException as e:
        raise e   # <-- pass it directly to FastAPI

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Backend service unavailable"
        )

    except Exception:
        logger.exception("Unexpected gateway error")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
