
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
)


# Test password hashing
password = "MyStrongPassword123"

hashed = hash_password(password)

print("Original password:", password)
print("Stored password hash:", hashed)
print("Password verification:", verify_password(password, hashed))
print("Wrong password verification:", verify_password("wrong", hashed))


# Test token generation
user_id = "user_123"

token = create_access_token(user_id)

print("\nGenerated token:", token)
print("Verified user ID:", verify_access_token(token))
print("Invalid token:", verify_access_token("invalid.token"))
