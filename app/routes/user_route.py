from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from extensions import db
from ..services import UserService
from ..schemas import UserCreateSchema, UserUpdateSchema, UserResponseSchema
from ..utils import build_error_response
from middleware.permission_extended import permission_required

user_bp = Blueprint("users", __name__, url_prefix="/users")


@user_bp.get("/")
@permission_required("user.view")
def index():
    users = UserService.get_all()
    response = UserResponseSchema(many=True)
    
    if not users:
        return jsonify(build_error_response(status=404, resource="User")), 404
        
    return jsonify(response.dump(users)), 200


@user_bp.get("/detail/<int:user_id>")
@permission_required("user.detail")
def detail(user_id: int):
    response = UserResponseSchema()
    user = UserService.get_by_id(user_id)
    
    if not user:
        return jsonify(build_error_response(status=404, resource="User", resource_id=user_id)), 404
        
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
        return jsonify(build_error_response(status=422, error=err)), 422
        

@user_bp.put("/edit/<int:user_id>")
@permission_required("user.edit")
def edit(user_id: int):
    try:
        user = UserService.get_by_id(user_id)
        if not user:
            return jsonify(build_error_response(status=404, resource="User", resource_id=user_id)), 404
        
        user_update_schema = UserUpdateSchema(user_id=user_id)
        response = UserResponseSchema()
        
        data = user_update_schema.load(
            request.get_json(silent=True) or {}
        )
        
        password = data.pop("password", None)
        role_id = data.pop("role_id", None)
        
        new_user = UserService.update(user, data, password, role_id)
        
        return jsonify(response.dump(new_user)), 200
        
    except ValidationError as err:
        db.session.rollback()
        return jsonify(build_error_response(status=422, error=err)), 422
    

@user_bp.delete("/delete/<int:user_id>")
@permission_required("user.delete")
def delete(user_id: int):
    user = UserService.get_by_id(user_id)
    if not user:
        return jsonify(build_error_response(status=404, resource="User", resource_id=user_id)), 404
    UserService.delete(user)
    return jsonify({
        "msg": "User deleted successfully",
        "status": 200
    }), 200
