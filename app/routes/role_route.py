from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from extensions import db
from middleware.permission_extended import permission_required
from ..schemas import RoleResponseSchema, RoleCreateSchema, RoleUpdateSchema
from ..services import RoleService
from ..repositories import filter_permissions_by_id, get_role_by_id
from ..utils import build_error_response

role_bp = Blueprint("roles", __name__, url_prefix="/roles")


@role_bp.get("/")
@permission_required("role.view")
def index():
    roles = RoleService.get_all()
    response = RoleResponseSchema(many=True)

    if not roles:
        return jsonify(build_error_response(status=404, resource="Role")), 404

    return jsonify(response.dump(roles)), 200


@role_bp.get("/detail/<int:role_id>")
@permission_required("role.detail")
def detail(role_id: int):
    role_response_schema = RoleResponseSchema()
    role = RoleService.get_by_id(role_id)

    if not role:
        return jsonify(build_error_response(status=404, resource="Role", resource_id=role_id)), 404
    return jsonify(role_response_schema.dump(role)), 200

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
        return jsonify(build_error_response(status=422, error=v_e)), 422

@role_bp.put("/edit/<int:role_id>")
@permission_required("role.edit")
def edit(role_id: int):
    try:
        
        role = get_role_by_id(role_id)
        if not role:
            return jsonify(build_error_response(status=404, resource="Role", resource_id=role_id)), 404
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
        return jsonify(build_error_response(status=422, error=v_e)), 422


@role_bp.delete("/delete/<int:role_id>")
@permission_required("role.delete")
def delete(role_id: int):

    role = get_role_by_id(role_id)
    if not role:
        return jsonify(build_error_response(status=404, resource="Role", resource_id=role_id)), 404
        
    RoleService.delete(role)
    return jsonify({
        "message": "Role deleted successfully.",
        "success": True
    }), 200

