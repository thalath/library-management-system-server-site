from flask import request, jsonify


def register_errorhandlers(app):

    @app.errorhandler(404)
    def handle_error_not_found(error):
        return jsonify({
            "messages": "This URL endpoint not found, Please check spelling and try again.",
            "error": error.description,
            "status": 404,
            "path": request.path,
            "method": request.method
        }), 404


    @app.errorhandler(415)
    def handle_error_not_support_type(error):
        return jsonify({
            "message": "Unsupport Type.",
            "error": error.description if error else "Unsupport media type.",
            "status": 415,
        }), 415

    @app.errorhandler(405)
    def handle_error_method_not_allowed(error):
        return jsonify({
            "message": f"This HTTP request URL not allowed to use {request.method} method.",
            "error": error.description,
            "status": 405,
            "path": request.path
        }), 405

    @app.errorhandler(500)
    def handle_error_internal_server_error(error):
        return jsonify({
            "message": "Internal server error.",
            "error": error.description,
            "status": 500,
            "path": request.path
        }), 500

    @app.errorhandler(400)
    def handle_error_bad_request(error):
        return jsonify({
            "message": error.description if error else "Bad request.",
            "error": "Bad request",
            "status": 400,
            "path": request.path
        }), 400
        
    @app.errorhandler(422)
    def handle_error_validations(error):
        return jsonify({
            "message": error.description,
            "error": "Invalid or missing JSON payload",
            "status": 422,
            "path": request.path
        }), 422

    @app.errorhandler(403)
    def handle_error_forbidden(error):
        return jsonify({
            "meessage": "You do not have permission to perform this action.",
            "error": error.description,
            "path": request.path
        }), 403
