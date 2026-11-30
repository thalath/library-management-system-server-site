from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from extensions import db
from middleware.permission_extended import permission_required
from ..schemas import RoleResponseSchema, RoleCreateSchema, RoleUpdateSchema
from ..services import RoleService
from ..repositories import filter_permissions_by_id, get_role_by_id

role_bp = Blueprint("roles", __name__, url_prefix="/roles")

# ========= message helpers ================
def _failed_message(status, error: ValidationError = None, r_id=None):
    
    response: dict = {}
    if status == 422:
        response = {
            "message": "Invalid or missinng JSON payload",
            "error": error.messages if error else "Validation failed, Please try again.",
            "status": status,
        }
    elif status == 404:
        response = {
            "message": f"Role with id: {r_id} was not found." if r_id else "Role not found.",
            "error": "file not found",
            "status": 404,
            "path": request.path
        }
    else:
        response = {
            "message": "Response has no status code",
            "Error": "Not Ok"
        }

    return response

@role_bp.get("/")
@permission_required("role.view")
def index():
    try:
        roles = RoleService.get_all()
        response = RoleResponseSchema(many=True)

        if not roles:
            return jsonify(_failed_message(status=404)), 404
            
        return jsonify(response.dump(roles)), 200
    
    except ValidationError as v_e:
        db.session.rollback()
        return jsonify(_failed_message(status=422, error=v_e)), 422

@role_bp.get("detail/<int:role_id>")
@permission_required("role.detail")
def detail(role_id: int):
    try:
        role_response_schema = RoleResponseSchema()
        role = RoleService.get_by_id(role_id)

        if not role:
            return jsonify(_failed_message(status=404, r_id=role_id)), 404
        return jsonify(role_response_schema.dump(role)), 200
    
    except ValidationError as v_e:
        db.session.rollback()
        return jsonify(_failed_message(status=422, error=v_e)), 422

@role_bp.post("/create")
@permission_required("role.create")
def create():
    try:
        schema = RoleCreateSchema()
        response_schema = RoleResponseSchema()
        data = schema.load(
            request.get_json()
        )
        
        permission_ids = data.pop("permission_ids")
        if permission_ids:
            permissions = filter_permissions_by_id(permission_ids)
            if len(permissions) != len(set(permission_ids)):
                return jsonify({
                    "message": "Some permissions do not exist."
                }), 422
    
        role = RoleService.create(data, permission_ids)
        
        return jsonify(response_schema.dump(role)), 201
    
    except ValidationError as v_e:
        db.session.rollback()
        return jsonify(_failed_message(status=422, error=v_e)), 422

@role_bp.put("/edit/<int:role_id>")
@permission_required("role.edit")
def edit(role_id: int):
    try:
        
        role = get_role_by_id(role_id)
        if not role:
            return jsonify(_failed_message(status=404)), 404
        response = RoleResponseSchema()
        
        schema = RoleUpdateSchema(role_id=role_id)
        data = schema.load(
            request.get_json()
        )
        
        permission_ids = data.pop("permission_ids", None)
        
        updated_role = RoleService.update(role, data, permission_ids)
        
        return jsonify(response.dump(updated_role)), 200
        
    except ValidationError as v_e:
        db.session.rollback()
        return jsonify(_failed_message(status=422, error=v_e)), 422


@role_bp.delete("/delete/<int:role_id>")
@permission_required("role.delete")
def delete(role_id: int):

    role = get_role_by_id(role_id)
    if not role:
        return jsonify(_failed_message(status=404, r_id=role_id)), 404
        
    RoleService.delete(role)
    return jsonify({
        "message": "Role deleted successfully.",
        "success": True
    }), 200

