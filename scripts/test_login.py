
from app.domain.user_service import login_user
from app.core.security import verify_access_token


email = "test.twiggy@example.com"

# Correct credentials
try:
    token = login_user(
        email=email,
        password="StrongPassword123",
    )

    print("Login successful!")
    print("Generated token:", token)
    print("Token belongs to user:", verify_access_token(token))

except ValueError as error:
    print("Login failed:", error)


# Incorrect password
try:
    login_user(
        email=email,
        password="WrongPassword123",
    )

except ValueError as error:
    print("\nWrong password test:", error)


# Unknown email
try:
    login_user(
        email="unknown@example.com",
        password="StrongPassword123",
    )

except ValueError as error:
    print("Unknown email test:", error)
