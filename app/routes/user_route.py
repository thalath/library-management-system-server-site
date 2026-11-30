from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from extensions import db
from ..services import UserService
from ..schemas import UserCreateSchema, UserUpdateSchema, UserResponseSchema
from middleware.permission_extended import permission_required

user_bp = Blueprint("users", __name__, url_prefix="/users")

# ================ error response helpers ===================
def _error_response(
    status: int,
    u_id: int=None,
    error: ValidationError = None
):
    response = {}
    if status == 404:
        response = {
            "message": f"User with id {u_id} was not found." if u_id else "User not found",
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

@user_bp.get("/")
@permission_required("user.view")
def index():
    users = UserService.get_all()
    response = UserResponseSchema(many=True)
    
    if not users:
        return jsonify(_error_response(status=404)), 404
        
    return jsonify(response.dump(users)), 200


@user_bp.get("/detail/<int:user_id>")
@jwt_required()
@permission_required("user.detail")
def detail(user_id: int):
    response = UserResponseSchema()
    user = UserService.get_by_id(user_id)
    
    if not user:
        return jsonify(_error_response(status=404, u_id=user_id)), 404
        
    return jsonify(response.dump(user)), 200
        

@user_bp.post("/create")
@permission_required("user.create")
def create():
    user_create_schema = UserCreateSchema()
    response = UserResponseSchema()
    try:
        data = user_create_schema.load(request.get_json())
        
        password = data.pop("password")
        role_id = data.pop("role_id", None)
        data.pop("confirmation_password", None)
        user = UserService.create(data, password, role_id)
        
        return jsonify(response.dump(user)), 201
        
    except ValidationError as err:
        db.session.rollback()
        return jsonify(_error_response(status=422, error=err)), 422
        

@user_bp.put("/edit/<int:user_id>")
@permission_required("user.edit")
def edit(user_id: int):
    try:
        user = UserService.get_by_id(user_id)
        if not user:
            return jsonify(_error_response(status=404, u_id=user_id)), 404
        
        user_update_schema = UserUpdateSchema(user_id=user_id)
        response = UserResponseSchema()
        
        data = user_update_schema.load(
            request.get_json(silent=True) or {}
        )
        
        password = data.pop("password", None)
        role_id = data.get("role_id", None)
        data.pop("is_active", None)
        
        new_user = UserService.update(user, data, password, role_id)
        
        return jsonify(response.dump(new_user)), 200
        
    except ValidationError as err:
        db.session.rollback()
        return jsonify(_error_response(status=422, error=err)), 422
    

@user_bp.delete("/delete/<int:user_id>")
@permission_required("user.delete")
def delete(user_id: int):
    user = UserService.get_by_id(user_id)
    if not user:
        return jsonify(_error_response(status=404, u_id=user_id)), 404
    UserService.delete(user)
    return jsonify({
        "msg": "User deleted successfully",
        "status": 200
    }), 200
