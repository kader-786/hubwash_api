# app/routers/Login_controller.py
from fastapi import APIRouter, HTTPException, Request, status
from app.models.login import (
    LoginRequest, LoginResponse, TokenData,
    RefreshTokenRequest, RefreshTokenResponse
)
from app.db import get_db_connection, call_function
from app.config import PG_CONFIG
from app.auth import (
    create_access_token, create_refresh_token,
    refresh_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
)
import traceback
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/login", tags=["Login"])


@router.post("/check-login", response_model=LoginResponse)
async def check_login(payload: LoginRequest, request: Request):
    """
    Authenticate user. Returns user data and JWT tokens in the response body.

    - **username**: Username
    - **password**: Password
    """
    try:
        client_ip = request.client.host if request.client else "unknown"

        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_login_json",
                {
                    "p_query_type": "CHECK_LOGIN",
                    "p_user_name":  payload.username,
                    "p_password":   payload.password,
                    "p_ip_address": client_ip
                }
            )

            if result:
                if isinstance(result, str):
                    result = json.loads(result)

                if isinstance(result, dict):
                    success = result.get("success", False)
                    message = result.get("message", "Login failed")
                    data    = result.get("data", None)

                    if success and data:
                        token_payload = {
                            "user_id":       data.get("user_id"),
                            "user_name":     data.get("user_name"),
                            "full_name":     data.get("full_name"),
                            "email":         data.get("email"),
                            "mobile":        data.get("mobile"),
                            "role_id":       data.get("role_id"),
                            "role_name":     data.get("role_name"),
                            "is_admin":      data.get("is_admin", False),
                            "access_rights": data.get("access_rights", ""),
                        }

                        access_token  = create_access_token(token_payload)
                        refresh_token = create_refresh_token(token_payload)

                        return LoginResponse(
                            success=True,
                            message=message,
                            data=data,
                            tokens=TokenData(
                                access_token=access_token,
                                refresh_token=refresh_token,
                                token_type="bearer",
                                expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
                            )
                        )
                    else:
                        return LoginResponse(success=False, message=message, data=None, tokens=None)

            return LoginResponse(
                success=False,
                message="No response from authentication server",
                data=None,
                tokens=None
            )

    except Exception as ex:
        logger.error(f"Login error: {str(ex)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(ex)}"
        )


@router.post("/refresh-token", response_model=RefreshTokenResponse)
async def refresh_token_endpoint(payload: RefreshTokenRequest):
    """
    Exchange a valid refresh token for a new access + refresh token pair.

    - **refresh_token**: A valid refresh token obtained from /check-login
    """
    try:
        new_access_token, new_refresh_token = await refresh_access_token(payload.refresh_token)

        return RefreshTokenResponse(
            success=True,
            message="Token refreshed successfully",
            tokens=TokenData(
                access_token=new_access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        )

    except HTTPException as he:
        raise he
    except Exception as ex:
        logger.error(f"Token refresh error: {str(ex)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(ex)}"
        )


@router.get("/health")
async def health_check():
    """Health check. Public — no authentication required."""
    return {
        "status":         "healthy",
        "service":        "Hubwash Login API",
        "authentication": "JWT Bearer"
    }
