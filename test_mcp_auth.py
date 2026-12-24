
import asyncio

from app.mcp.auth import TwiggyTokenVerifier
from app.domain.user_service import create_evaluation_user


async def main():
    token = create_evaluation_user(
    diet="veg",
    allergens=[],
    city="Bengaluru",
    budget=500,
)

    verifier = TwiggyTokenVerifier()

    # Valid token
    valid_result = await verifier.verify_token(token)

    assert valid_result is not None
    print("Valid token accepted:", valid_result.subject)

    # Invalid token
    invalid_result = await verifier.verify_token("invalid.token")

    assert invalid_result is None
    print("Invalid token rejected successfully")


asyncio.run(main())
