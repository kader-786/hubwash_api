# app/routers/User_controller.py
from fastapi import APIRouter, HTTPException, status, Depends
from app.models.user import (
    UserRequest, UserInsertRequest, UserUpdateRequest,
    UserDeleteRequest, UserResponse
)
from app.db import get_db_connection, call_function
from app.config import PG_CONFIG
from app.auth import get_current_user
import traceback
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/user", tags=["User Management"])


@router.get("/get-all", response_model=UserResponse)
async def get_all_users(current_user: dict = Depends(get_current_user)):
    """Get all active users. Requires authentication."""
    try:
        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_user_master",
                {"p_query_type": "SELECT-ALL", "p_user_id": None}
            )

        if result:
            if isinstance(result, str):
                result = json.loads(result)
            if isinstance(result, dict):
                return UserResponse(
                    success=result.get("success", False),
                    status_code=result.get("status_code", 200),
                    message=result.get("message", ""),
                    data=result.get("data")
                )

        return UserResponse(success=False, status_code=500, message="No response from database", data=None)

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.post("/get-by-id", response_model=UserResponse)
async def get_user_by_id(
    payload: UserRequest,
    current_user: dict = Depends(get_current_user)
):
    """Get a user by user_id. Requires authentication."""
    try:
        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_user_master",
                {"p_query_type": "SELECT-BY-ID", "p_user_id": payload.user_id}
            )

        if result:
            if isinstance(result, str):
                result = json.loads(result)
            if isinstance(result, dict):
                return UserResponse(
                    success=result.get("success", False),
                    status_code=result.get("status_code", 200),
                    message=result.get("message", ""),
                    data=result.get("data")
                )

        return UserResponse(success=False, status_code=500, message="No response from database", data=None)

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.post("/insert", response_model=UserResponse)
async def insert_user(
    payload: UserInsertRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Insert a new user. Requires authentication.

    Result codes: 1=inserted, 4=duplicate username, 0=error

    - **password**: Required for new users
    - **email** / **mobile**: Optional
    """
    try:
        current_user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_user_master_insert(%s,%s,%s,%s,%s,%s,%s,%s)",
                    ('User_Management', current_user_id, payload.user_name, payload.password,
                     payload.full_name, payload.email, payload.mobile, payload.role_id)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 1:
            return UserResponse(success=True,  status_code=201, message="User inserted successfully",
                                data={"result_code": result_code, "action": "inserted"})
        elif result_code == 4:
            return UserResponse(success=False, status_code=409, message="Username already exists",
                                data={"result_code": result_code, "action": "duplicate"})
        else:
            return UserResponse(success=False, status_code=500, message="Failed to insert user",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.put("/update", response_model=UserResponse)
async def update_user(
    payload: UserUpdateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing user. Requires authentication.

    Result codes: 2=updated, 4=duplicate username, 0=not found/error

    - **password**: Pass empty string or null to keep existing password unchanged
    """
    try:
        current_user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_user_master_update(%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    ('User_Management', current_user_id, payload.user_id,
                     payload.user_name, payload.password, payload.full_name,
                     payload.email, payload.mobile, payload.role_id)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 2:
            return UserResponse(success=True,  status_code=200, message="User updated successfully",
                                data={"result_code": result_code, "action": "updated"})
        elif result_code == 4:
            return UserResponse(success=False, status_code=409, message="Username already exists for another user",
                                data={"result_code": result_code, "action": "duplicate"})
        elif result_code == 0:
            return UserResponse(success=False, status_code=404, message="User not found or update failed",
                                data={"result_code": result_code})
        else:
            return UserResponse(success=False, status_code=500, message="Failed to update user",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.delete("/delete", response_model=UserResponse)
async def delete_user(
    payload: UserDeleteRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Soft-delete a user (sets status=0). Requires authentication.

    Result codes: 3=deleted, 0=not found/already deleted
    """
    try:
        current_user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_user_master_delete(%s,%s,%s)",
                    ('User_Management', current_user_id, payload.delete_user_id)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 3:
            return UserResponse(success=True,  status_code=200, message="User deleted successfully",
                                data={"result_code": result_code, "action": "deleted"})
        elif result_code == 0:
            return UserResponse(success=False, status_code=404, message="User not found or already deleted",
                                data={"result_code": result_code})
        else:
            return UserResponse(success=False, status_code=500, message="Failed to delete user",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")
