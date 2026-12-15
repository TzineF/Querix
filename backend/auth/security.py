import jwt

from jwt import PyJWKClient
from backend.config import get_settings

settings = get_settings()

jwks_client = PyJWKClient(
    settings.neon_auth_jwks_url,
    cache_jwk_set=True,
    lifespan=300,
    timeout=10
)


def verify_access_token(token: str) -> dict:

    signing_key = jwks_client.get_signing_key_from_jwt(token)

    payload = jwt.decode(
        token,
        signing_key.key,
        algorithms=[settings.neon_auth_algorithm],
        issuer=settings.neon_auth_issuer,
        audience=settings.neon_auth_audience,
        options={
            "require": ["exp", "sub", "iss", "aud"]
        }
    )

    if not isinstance(payload["sub"], str) or not payload["sub"].strip():
        raise jwt.InvalidTokenError("Invalid user identifier")

    return payload