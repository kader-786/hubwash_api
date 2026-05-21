# app/routers/Role_controller.py
from fastapi import APIRouter, HTTPException, status, Depends
from app.models.role import (
    RoleRequest, RoleInsertRequest, RoleUpdateRequest,
    RoleDeleteRequest, RoleResponse
)
from app.db import get_db_connection, call_function
from app.config import PG_CONFIG
from app.auth import get_current_user
import traceback
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/role", tags=["Role Management"])


@router.get("/get-all", response_model=RoleResponse)
async def get_all_roles(current_user: dict = Depends(get_current_user)):
    """Get all active roles. Requires authentication."""
    try:
        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_role_master",
                {"p_query_type": "SELECT-ALL", "p_role_id": None}
            )

        if result:
            if isinstance(result, str):
                result = json.loads(result)
            if isinstance(result, dict):
                return RoleResponse(
                    success=result.get("success", False),
                    status_code=result.get("status_code", 200),
                    message=result.get("message", ""),
                    data=result.get("data")
                )

        return RoleResponse(success=False, status_code=500, message="No response from database", data=None)

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.post("/get-by-id", response_model=RoleResponse)
async def get_role_by_id(
    payload: RoleRequest,
    current_user: dict = Depends(get_current_user)
):
    """Get a role by role_id. Requires authentication."""
    try:
        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_role_master",
                {"p_query_type": "SELECT-BY-ID", "p_role_id": payload.role_id}
            )

        if result:
            if isinstance(result, str):
                result = json.loads(result)
            if isinstance(result, dict):
                return RoleResponse(
                    success=result.get("success", False),
                    status_code=result.get("status_code", 200),
                    message=result.get("message", ""),
                    data=result.get("data")
                )

        return RoleResponse(success=False, status_code=500, message="No response from database", data=None)

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.get("/get-all-modules", response_model=RoleResponse)
async def get_all_modules(current_user: dict = Depends(get_current_user)):
    """Get all active modules from com_module_master. Requires authentication."""
    try:
        with get_db_connection() as conn:
            result = call_function(
                conn,
                f"{PG_CONFIG['schema']}.com_spr_role_master",
                {"p_query_type": "MODULE-SELECT-ALL", "p_role_id": None}
            )

        if result:
            if isinstance(result, str):
                result = json.loads(result)
            if isinstance(result, dict):
                return RoleResponse(
                    success=result.get("success", False),
                    status_code=result.get("status_code", 200),
                    message=result.get("message", ""),
                    data=result.get("data")
                )

        return RoleResponse(success=False, status_code=500, message="No response from database", data=None)

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.post("/insert", response_model=RoleResponse)
async def insert_role(
    payload: RoleInsertRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Insert a new role. Requires authentication.

    Result codes: 1=inserted, 4=duplicate name, 0=error
    """
    try:
        user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_role_master_insert(%s,%s,%s,%s,%s,%s)",
                    ('Role_Management', user_id, payload.role_name,
                     payload.access_rights, payload.is_admin, payload.remarks)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 1:
            return RoleResponse(success=True,  status_code=201, message="Role inserted successfully",
                                data={"result_code": result_code, "action": "inserted"})
        elif result_code == 4:
            return RoleResponse(success=False, status_code=409, message="Role name already exists",
                                data={"result_code": result_code, "action": "duplicate"})
        else:
            return RoleResponse(success=False, status_code=500, message="Failed to insert role",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.put("/update", response_model=RoleResponse)
async def update_role(
    payload: RoleUpdateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing role. Requires authentication.

    Result codes: 2=updated, 4=duplicate name, 0=not found/error
    """
    try:
        user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_role_master_update(%s,%s,%s,%s,%s,%s,%s)",
                    ('Role_Management', user_id, payload.role_id,
                     payload.role_name, payload.access_rights, payload.is_admin, payload.remarks)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 2:
            return RoleResponse(success=True,  status_code=200, message="Role updated successfully",
                                data={"result_code": result_code, "action": "updated"})
        elif result_code == 4:
            return RoleResponse(success=False, status_code=409, message="Role name already exists for another role",
                                data={"result_code": result_code, "action": "duplicate"})
        elif result_code == 0:
            return RoleResponse(success=False, status_code=404, message="Role not found or update failed",
                                data={"result_code": result_code})
        else:
            return RoleResponse(success=False, status_code=500, message="Failed to update role",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")


@router.delete("/delete", response_model=RoleResponse)
async def delete_role(
    payload: RoleDeleteRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Soft-delete a role (sets status=0). Requires authentication.

    Result codes: 3=deleted, 0=not found/already deleted
    """
    try:
        user_id = current_user.get("user_id")

        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"SELECT * FROM {PG_CONFIG['schema']}.com_spr_role_master_delete(%s,%s,%s)",
                    ('Role_Management', user_id, payload.role_id)
                )
                result      = cursor.fetchone()
                result_code = result[0] if result else 0
                conn.commit()

        if result_code == 3:
            return RoleResponse(success=True,  status_code=200, message="Role deleted successfully",
                                data={"result_code": result_code, "action": "deleted"})
        elif result_code == 0:
            return RoleResponse(success=False, status_code=404, message="Role not found or already deleted",
                                data={"result_code": result_code})
        else:
            return RoleResponse(success=False, status_code=500, message="Failed to delete role",
                                data={"result_code": result_code})

    except Exception as ex:
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(ex)}")
