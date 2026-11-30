from flask import request, jsonify


def register_errorhandlers(app):

    @app.errorhandler(404)
    def handle_error_not_found(error):
        return jsonify({
            "messages": "This URL endpoint not found, Please check spelling and try again.",
            "error": "file not found.",
            "status": 404,
            "path": request.path,
            "method": request.method
        }), 404

    @app.errorhandler(405)
    def handle_error_method_not_allowed(error):
        return jsonify({
            "message": f"This HTTP request URL not allowed to use {request.method} method.",
            "error": "method not allowed.",
            "status": 405,
            "path": request.path
        }), 405

    @app.errorhandler(500)
    def handle_error_internal_server_error(error):
        return jsonify({
            "message": "Server error accured.",
            "error": "Internal server error.",
            "status": 500,
            "path": request.path
        }), 500

    @app.errorhandler(400)
    def handle_error_bad_request(error):
        return jsonify({
            "message": error.messages if error else "Bad request.",
            "error": "Bad request",
            "status": 400,
            "path": request.path
        }), 400
        
    @app.errorhandler(422)
    def handle_error_validations(error):
        return jsonify({
            "message": str(error),
            "error": "Invalid or missing JSON payload",
            "status": 422,
            "path": request.path
        }), 422

    @app.errorhandler(403)
    def handle_error_forbidden(error):
        return jsonify({
            "meessage": "You do not have permission to perform this action.",
            "error": error,
            "path": request.path
        }), 403
