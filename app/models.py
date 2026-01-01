
from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Date
from app.database import Base

class ClientMT(Base):
    __tablename__ = "client_mt"

    client_id = Column(Integer, primary_key=True)
    api_key = Column(String, unique=True, index=True)


class UsersAccessClientWise(Base):
    __tablename__ = "users_access_client_wise"

    client_id = Column(Integer, primary_key=True)
    total_limit = Column(Integer)
    rate_limit = Column(Integer)
    current_access = Column(Integer)
    current_date = Column(Date)


class ClientAccessEndpoint(Base):
    __tablename__ = "client_access_endpoint"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer)
    endpoint = Column(String)


class ClientRequestLog(Base):
    __tablename__ = "client_request_log"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, index=True)
    request_time = Column(DateTime, default=datetime.utcnow)