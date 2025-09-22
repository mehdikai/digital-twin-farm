# auth/routes.py
from flask import Blueprint, request, jsonify
from .models import User
from .utils import (
    hash_password, 
    verify_password, 
    generate_token,
    validate_password_strength,
    validate_email,
    validate_username,
    create_auth_response,
    create_error_response
)

# Create auth blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return create_error_response("No data provided", 400)
        
        username = data.get('username', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validate input
        if not username or not email or not password:
            return create_error_response("Username, email, and password are required", 400)
        
        # Validate username
        username_valid, username_msg = validate_username(username)
        if not username_valid:
            return create_error_response(username_msg, 400)
        
        # Validate email
        email_valid, email_msg = validate_email(email)
        if not email_valid:
            return create_error_response(email_msg, 400)
        
        # Validate password strength
        password_valid, password_msg = validate_password_strength(password)
        if not password_valid:
            return create_error_response(password_msg, 400)
        
        # Check if user already exists
        existing_user_username = User.get_by_username(username)
        if existing_user_username:
            return create_error_response("Username already exists", 409)
        
        existing_user_email = User.get_by_email(email)
        if existing_user_email:
            return create_error_response("Email already exists", 409)
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create user
        user = User.create(username, email, password_hash)
        
        # Generate token
        token = generate_token(user.id, user.username)
        
        # Update last login
        user.update_last_login()
        
        return jsonify(create_auth_response(user, token)), 201
        
    except ValueError as e:
        return create_error_response(str(e), 409)
    except Exception as e:
        print(f"Registration error: {e}")
        return create_error_response("Internal server error", 500)

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return create_error_response("No data provided", 400)
        
        # Accept either username or email for login
        username_or_email = data.get('username', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Use username_or_email if provided, otherwise use email
        login_identifier = username_or_email or email
        
        if not login_identifier or not password:
            return create_error_response("Username/email and password are required", 400)
        
        # Try to find user by username first, then by email
        user = User.get_by_username(login_identifier)
        if not user and '@' in login_identifier:
            user = User.get_by_email(login_identifier)
        
        if not user:
            return create_error_response("Invalid credentials", 401)
        
        # Verify password
        if not verify_password(password, user.password_hash):
            return create_error_response("Invalid credentials", 401)
        
        # Generate token
        token = generate_token(user.id, user.username)
        
        # Update last login
        user.update_last_login()
        
        return jsonify(create_auth_response(user, token)), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return create_error_response("Internal server error", 500)

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current user profile (requires authentication)"""
    try:
        # This endpoint will be protected by middleware
        # The user info will be added to request by the middleware
        user_id = getattr(request, 'user_id', None)
        
        if not user_id:
            return create_error_response("Authentication required", 401)
        
        user = User.get_by_id(user_id)
        if not user:
            return create_error_response("User not found", 404)
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        print(f"Get current user error: {e}")
        return create_error_response("Internal server error", 500)

@auth_bp.route('/validate', methods=['POST'])
def validate_token():
    """Validate JWT token"""
    try:
        from .utils import extract_token_from_header, decode_token
        
        authorization_header = request.headers.get('Authorization')
        
        if not authorization_header:
            return create_error_response("Authorization header missing", 401)
        
        try:
            token = extract_token_from_header(authorization_header)
            payload = decode_token(token)
            
            # Check if user still exists
            user = User.get_by_id(payload['user_id'])
            if not user:
                return create_error_response("User not found", 404)
            
            return jsonify({
                'success': True,
                'valid': True,
                'user': user.to_dict(),
                'expires_at': payload.get('exp')
            }), 200
            
        except Exception as e:
            return create_error_response(str(e), 401)
            
    except Exception as e:
        print(f"Token validation error: {e}")
        return create_error_response("Internal server error", 500)

@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh JWT token"""
    try:
        from .utils import extract_token_from_header, decode_token
        
        authorization_header = request.headers.get('Authorization')
        
        if not authorization_header:
            return create_error_response("Authorization header missing", 401)
        
        try:
            token = extract_token_from_header(authorization_header)
            payload = decode_token(token)
            
            # Get user
            user = User.get_by_id(payload['user_id'])
            if not user:
                return create_error_response("User not found", 404)
            
            # Generate new token
            new_token = generate_token(user.id, user.username)
            
            return jsonify({
                'success': True,
                'token': new_token,
                'user': user.to_dict()
            }), 200
            
        except Exception as e:
            return create_error_response(str(e), 401)
            
    except Exception as e:
        print(f"Token refresh error: {e}")
        return create_error_response("Internal server error", 500)

# Health check endpoint
@auth_bp.route('/health', methods=['GET'])
def health_check():
    """Auth service health check"""
    return jsonify({
        'success': True,
        'service': 'auth',
        'status': 'healthy',
        'message': 'Authentication service is running'
    }), 200