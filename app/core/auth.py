
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.security import verify_access_token
from app.db.connection import get_connection


bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    """
    Authenticate a request using its Bearer token.

    Returns the authenticated user's database record.
    """

    token = credentials.credentials

    # 1. Verify token signature and expiry.
    user_id = verify_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
        )

    # 2. Confirm that the user exists in the database.
    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT
                id,
                email,
                full_name,
                city,
                address,
                diet,
                allergens_json,
                default_budget
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

    finally:
        connection.close()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User associated with token does not exist.",
        )

    return dict(user)
