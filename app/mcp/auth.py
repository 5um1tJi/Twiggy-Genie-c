
from fastmcp.server.auth import AccessToken, TokenVerifier

from app.core.security import verify_access_token
from app.db.connection import get_connection


class TwiggyTokenVerifier(TokenVerifier):
    """
    Validates Twiggy Bearer tokens using the existing
    authentication system.
    """

    async def verify_token(self, token: str) -> AccessToken | None:
        # Validate token signature and expiry.
        user_id = verify_access_token(token)

        if user_id is None:
            return None

        # Confirm that the user still exists in the database.
        connection = get_connection()

        try:
            user = connection.execute(
                "SELECT id FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
        finally:
            connection.close()

        if user is None:
            return None

        return AccessToken(
            token=token,
            client_id=user_id,
            scopes=[],
            subject=user_id,
        )
