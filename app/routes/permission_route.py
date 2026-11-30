from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from middleware.permission_extended import permission_required
from ..services import PermissionService
from ..schemas import PermissionResponseSchema, PermissionCreateSchema, PermissionUpdateSchema

perm_bp = Blueprint("permissions", __name__, url_prefix="/permissions")

# ================ error response helpers ===================
def _error_response(
    status: int,
    p_id: int=None,
    error: ValidationError = None
):
    response = {}
    if status == 404:
        response = {
            "message": f"Permission with id {p_id} was not found." if p_id else "Permission not found",
            "error": "file not found.",
            "status": status,
            "path": request.path
        }
    if status == 422:
        response = {
            "message": "Invalid or missing JSON payload.",
            "error": error.messages if error else "Invalid JSON payload.",
            "status": 422,
            "path": request.path
        }
    return response

@perm_bp.get("/")
@jwt_required()
@permission_required("permission.view")
def index():
    try:
        perms = PermissionService.get_all()
        response = PermissionResponseSchema(many=True)
        
        if not perms:
            return jsonify(_error_response(status=404)), 404
            
        return jsonify(response.dump(perms)), 200
    
    except ValidationError as v_e:
        return jsonify(_error_response(status=422, error=v_e)), 422
        

@perm_bp.get("/detail/<int:perm_id>")
@jwt_required()
@permission_required("permission.detail")
def detail(perm_id: int):
    
    perm = PermissionService.get_by_id(perm_id)
    response = PermissionResponseSchema()
    if perm is None:
        return jsonify(_error_response(status=404, p_id=perm_id)), 404
    return jsonify(response.dump(perm)), 200

@perm_bp.post("/create")
@jwt_required()
@permission_required("permission.create")
def create():
    try:
        schema = PermissionCreateSchema()
        data = schema.load(request.get_json())
        response = PermissionResponseSchema()
        perm = PermissionService.create(data)
        
        return jsonify(response.dump(perm)), 201
    
    except ValidationError as v_e:
        return jsonify(_error_response(status=422, error=v_e)), 422


@perm_bp.put("/edit/<int:perm_id>")
@jwt_required()
@permission_required("permission.edit")
def edit(perm_id: int):
    schema = PermissionUpdateSchema(perm_id=perm_id)
    response = PermissionResponseSchema()
    
    try:
        perm = PermissionService.get_by_id(perm_id)
        data = schema.load(
            request.get_json(silent=True) or {}
        )

        if not perm:
            return jsonify(_error_response(status=404, p_id=404)), 404
            
        new_perm = PermissionService.update(perm, data)
        return jsonify(response.dump(new_perm)), 200
    
    except ValidationError as err:
        return jsonify(_error_response(status=422, error=err)), 422
    

@perm_bp.delete("/delete/<int:perm_id>")
@jwt_required()
@permission_required("permission.delete")
def delete(perm_id: int):
    perm = PermissionService.get_by_id(perm_id)
    if not perm:
        return jsonify(_error_response(status=404, p_id=perm_id)), 404

    PermissionService.delete(perm)
    return jsonify({
        "msg": "Permission deleted successfully.",
        "status": 200
    }), 200
