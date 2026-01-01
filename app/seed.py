from datetime import date
from database import SessionLocal, engine
from models import Base, ClientMT, UsersAccessClientWise, ClientAccessEndpoint

Base.metadata.create_all(bind=engine)

db = SessionLocal()

client = ClientMT(
    client_id=1,
    api_key="test-key-123"
)
db.add(client)

usage = UsersAccessClientWise(
    client_id=1,
    total_limit=100,
    rate_limit=4,
    current_access=0,
    current_date=date.today()
)
db.add(usage)

# --- Allowed endpoints ---
endpoints = [
    ClientAccessEndpoint(client_id=1, endpoint="/users"),
    ClientAccessEndpoint(client_id=1, endpoint="/users/1"),
    ClientAccessEndpoint(client_id=1, endpoint="/posts"),
    ClientAccessEndpoint(client_id=1, endpoint="/posts/1"),
    ClientAccessEndpoint(client_id=1, endpoint="/posts/1/comments"),
    ClientAccessEndpoint(client_id=1, endpoint="/todos"),
]

db.add_all(endpoints)
db.commit()
db.close()

print("All endpoints inserted successfully")
