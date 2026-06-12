import sys
from backend.app.db.database import SessionLocal
from backend.app.db.models import Email

db = SessionLocal()
try:
    emails = db.query(Email).all()
    print(f"Total emails: {len(emails)}")
    for e in emails:
        print(f"ID: {e.id} | Subject: {e.subject} | Category: {e.category} | Urgency: {e.urgency} | Status: {e.status}")
finally:
    db.close()
