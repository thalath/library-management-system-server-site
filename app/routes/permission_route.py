from extensions import db
from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from middleware.permission_extended import permission_required
from ..services import PermissionService
from ..schemas import PermissionResponseSchema, PermissionCreateSchema, PermissionUpdateSchema
from ..utils import build_error_response

perm_bp = Blueprint("permissions", __name__, url_prefix="/permissions")


@perm_bp.get("/")
@permission_required("permission.view")
def index():
    perms = PermissionService.get_all()
    response = PermissionResponseSchema(many=True)

    if not perms:
        return jsonify(build_error_response(status=404, resource="Permission")), 404

    return jsonify(response.dump(perms)), 200
        

@perm_bp.get("/detail/<int:perm_id>")
@permission_required("permission.detail")
def detail(perm_id: int):
    
    perm = PermissionService.get_by_id(perm_id)
    response = PermissionResponseSchema()
    if perm is None:
        return jsonify(build_error_response(status=404, resource="Permission", resource_id=perm_id)), 404
    return jsonify(response.dump(perm)), 200

@perm_bp.post("/create")
@permission_required("permission.create")
def create():
    try:
        schema = PermissionCreateSchema()
        data = schema.load(request.get_json())
        response = PermissionResponseSchema()
        perm = PermissionService.create(data)
        
        return jsonify(response.dump(perm)), 201
    
    except ValidationError as v_e:
        db.session.rollback()
        return jsonify(build_error_response(status=422, error=v_e)), 422


@perm_bp.put("/edit/<int:perm_id>")
@permission_required("permission.edit")
def edit(perm_id: int):
    schema = PermissionUpdateSchema(perm_id=perm_id)
    response = PermissionResponseSchema()
    
    try:
        perm = PermissionService.get_by_id(perm_id)

        if not perm:
            return jsonify(build_error_response(status=404, resource="Permission", resource_id=perm_id)), 404
        data = schema.load(request.get_json())
            
        new_perm = PermissionService.update(perm, data)
        return jsonify(response.dump(new_perm)), 200
    
    except ValidationError as err:
        db.session.rollback()
        return jsonify(build_error_response(status=422, error=err)), 422
    

@perm_bp.delete("/delete/<int:perm_id>")
@permission_required("permission.delete")
def delete(perm_id: int):
    perm = PermissionService.get_by_id(perm_id)
    if not perm:
        return jsonify(build_error_response(status=404, resource="Permission", resource_id=perm_id)), 404

    PermissionService.delete(perm)
    return jsonify({
        "msg": "Permission deleted successfully.",
        "status": 200
    }), 200
