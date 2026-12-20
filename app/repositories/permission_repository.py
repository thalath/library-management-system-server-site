from extensions import db
from ..models import Permission

def get_permission_by_id(perm_id: int):
    return db.session.get(Permission, perm_id)

def get_all_permissions():
    return Permission.query.all()

def filter_permissions_by_id(permission_ids):
    return Permission.query.filter(
        Permission.id.in_(permission_ids)
    ).all()
    
def filter_permissions_by_name(name):
    return Permission.query.filter_by(name=name).first()

def add_permission(perm: Permission):
    db.session.add(perm)
    db.session.commit()

    return perm