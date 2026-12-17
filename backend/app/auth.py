"""Supabase sign-in check. Every authed route depends on `current_user_id`.

The browser signs in with supabase-js and sends the access token as `Authorization: Bearer <token>`.
Tokens are verified with the project's public signing keys (JWKS, ES256/RS256). Older projects that still use the
shared JWT secret (HS256) work when SUPABASE_JWT_SECRET is set.
"""

import uuid
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import Settings, get_settings

_bearer = HTTPBearer(auto_error=False)
ASYMMETRIC_ALGS = ["ES256", "RS256"]


@lru_cache
def get_jwks_client(url: str) -> jwt.PyJWKClient:
    # Keys are cached in memory; a new key id (after rotation) triggers one refetch.
    return jwt.PyJWKClient(url, cache_keys=True, lifespan=3600)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def verify_token(token: str, settings: Settings) -> uuid.UUID:
    """Return the user id (`sub`) of a valid Supabase access token, or raise 401."""
    try:
        header = jwt.get_unverified_header(token)
        alg = header.get("alg")
        if alg == "HS256":
            if not settings.supabase_jwt_secret:
                raise _unauthorized("Token algorithm not accepted")
            key: object = settings.supabase_jwt_secret
            algorithms = ["HS256"]
        elif alg in ASYMMETRIC_ALGS:
            key = get_jwks_client(settings.jwks_url).get_signing_key_from_jwt(token).key
            algorithms = ASYMMETRIC_ALGS
        else:
            raise _unauthorized("Token algorithm not accepted")
        claims = jwt.decode(
            token,
            key=key,
            algorithms=algorithms,
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options={"require": ["exp", "sub", "aud"]},
        )
        return uuid.UUID(claims["sub"])
    except HTTPException:
        raise
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Session expired")
    except (jwt.PyJWTError, ValueError):
        raise _unauthorized("Invalid token")


def current_user_id(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    settings: Settings = Depends(get_settings),
) -> uuid.UUID:
    if creds is None or creds.scheme.lower() != "bearer":
        raise _unauthorized("Not signed in")
    return verify_token(creds.credentials, settings)
