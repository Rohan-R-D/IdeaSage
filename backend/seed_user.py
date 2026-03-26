from database import SessionLocal
from models import User
from auth import hash_password

def seed():
    db = SessionLocal()
    # Check if user exists
    user = db.query(User).filter(User.email == "test@smartsage.com").first()
    if not user:
        new_user = User(
            name="Test User",
            email="test@smartsage.com",
            hashed_password=hash_password("password123"),
            is_active=True
        )
        db.add(new_user)
        db.commit()
        print("User seeded: test@smartsage.com / password123")
    else:
        print("User already exists")
    db.close()

if __name__ == "__main__":
    seed()
