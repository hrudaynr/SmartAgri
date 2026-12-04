from getpass import getpass

from app.labour_models import Labourer
from app.auth_models import User
from app.database import SessionLocal
from pwdlib import PasswordHash

db = SessionLocal()
password_hash = PasswordHash.recommended()

try:
    # Find Hrithik's worker profile
    labourer = db.query(Labourer).filter(
        Labourer.id == 4
    ).first()

    if not labourer:
        print("Worker profile not found!")
        raise SystemExit

    # Get a separate login phone number
    phone = input("Enter Hrithik's new login phone number: ").strip()

    # Check phone availability
    existing_user = db.query(User).filter(
        User.phone == phone
    ).first()

    if existing_user:
        print("This phone number is already registered!")
        raise SystemExit

    # Prevent duplicate worker accounts
    existing_worker = db.query(User).filter(
        User.labourer_id == 4
    ).first()

    if existing_worker:
        print("This worker already has a login account!")
        raise SystemExit

    password = getpass("Enter new password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters!")
        raise SystemExit

    # Create worker login
    new_user = User(
        name=labourer.name,
        phone=phone,
        password_hash=password_hash.hash(password),
        role="worker",
        labourer_id=labourer.id
    )

    db.add(new_user)
    db.commit()

    print("\nWorker account created successfully!")
    print("Name:", new_user.name)
    print("Phone:", new_user.phone)
    print("Role:", new_user.role)
    print("Labourer ID:", new_user.labourer_id)

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()