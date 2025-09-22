# auth/middleware.py
from functools import wraps
from flask import request, jsonify, g
from .models import User
from .utils import extract_token_from_header, decode_token, create_error_response

def token_required(f):
    """Decorator to require valid JWT token for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Get authorization header
            authorization_header = request.headers.get('Authorization')
            
            if not authorization_header:
                return jsonify(create_error_response("Authentication required", 401)[0]), 401
            
            # Extract token
            try:
                token = extract_token_from_header(authorization_header)
            except Exception as e:
                return jsonify(create_error_response(str(e), 401)[0]), 401
            
            # Decode and validate token
            try:
                payload = decode_token(token)
            except Exception as e:
                return jsonify(create_error_response(str(e), 401)[0]), 401
            
            # Get user from database
            user = User.get_by_id(payload['user_id'])
            if not user:
                return jsonify(create_error_response("User not found", 404)[0]), 404
            
            # Add user info to request context
            request.user_id = user.id
            request.user = user
            g.current_user = user
            g.user_id = user.id
            
            return f(*args, **kwargs)
            
        except Exception as e:
            print(f"Token validation error: {e}")
            return jsonify(create_error_response("Authentication failed", 401)[0]), 401
    
    return decorated_function

def optional_token(f):
    """Decorator for routes where authentication is optional"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Get authorization header
            authorization_header = request.headers.get('Authorization')
            
            if authorization_header:
                try:
                    # Try to validate token if provided
                    token = extract_token_from_header(authorization_header)
                    payload = decode_token(token)
                    
                    # Get user from database
                    user = User.get_by_id(payload['user_id'])
                    if user:
                        # Add user info to request context
                        request.user_id = user.id
                        request.user = user
                        g.current_user = user
                        g.user_id = user.id
                    
                except Exception:
                    # If token is invalid, continue without authentication
                    # but don't add user info to context
                    pass
            
            return f(*args, **kwargs)
            
        except Exception as e:
            print(f"Optional token validation error: {e}")
            # Continue without authentication on error
            return f(*args, **kwargs)
    
    return decorated_function

def admin_required(f):
    """Decorator for admin-only routes (for future use)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # First check if user is authenticated
        try:
            # Get authorization header
            authorization_header = request.headers.get('Authorization')
            
            if not authorization_header:
                return jsonify(create_error_response("Authentication required", 401)[0]), 401
            
            # Extract and validate token
            token = extract_token_from_header(authorization_header)
            payload = decode_token(token)
            
            # Get user from database
            user = User.get_by_id(payload['user_id'])
            if not user:
                return jsonify(create_error_response("User not found", 404)[0]), 404
            
            # For now, all authenticated users are considered admins
            # In the future, you can add role-based checks here
            # Example: if not user.is_admin:
            #     return jsonify(create_error_response("Admin access required", 403)[0]), 403
            
            # Add user info to request context
            request.user_id = user.id
            request.user = user
            g.current_user = user
            g.user_id = user.id
            
            return f(*args, **kwargs)
            
        except Exception as e:
            print(f"Admin validation error: {e}")
            return jsonify(create_error_response("Admin access required", 403)[0]), 403
    
    return decorated_function

def get_current_user():
    """Helper function to get current authenticated user"""
    return getattr(g, 'current_user', None)

def get_current_user_id():
    """Helper function to get current authenticated user ID"""
    return getattr(g, 'user_id', None)

def is_authenticated():
    """Helper function to check if current request is authenticated"""
    return hasattr(g, 'current_user') and g.current_user is not None