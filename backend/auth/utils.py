# auth/utils.py
import jwt
import bcrypt
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple

# JWT Configuration
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-super-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_DELTA = timedelta(hours=24)  # Token expires in 24 hours

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    # Generate salt and hash password
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
    return password_hash.decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception:
        return False

def generate_token(user_id: int, username: str) -> str:
    """Generate JWT token for user"""
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.utcnow() + JWT_EXPIRATION_DELTA,
        'iat': datetime.utcnow()
    }
    
    try:
        token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return token
    except Exception as e:
        raise Exception(f"Token generation failed: {str(e)}")

def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception("Token has expired")
    except jwt.InvalidTokenError:
        raise Exception("Invalid token")
    except Exception as e:
        raise Exception(f"Token validation failed: {str(e)}")

def extract_token_from_header(authorization_header: str) -> str:
    """Extract token from Authorization header"""
    if not authorization_header:
        raise Exception("Authorization header missing")
    
    # Expected format: "Bearer <token>"
    try:
        bearer, token = authorization_header.split(' ', 1)
        if bearer.lower() != 'bearer':
            raise Exception("Invalid authorization header format")
        return token
    except ValueError:
        raise Exception("Invalid authorization header format")

def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number"
    
    # Check for special characters
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not any(c in special_chars for c in password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"

def validate_email(email: str) -> tuple[bool, str]:
    """Basic email validation"""
    import re
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not email:
        return False, "Email is required"
    
    if len(email) > 100:
        return False, "Email is too long"
    
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    
    return True, "Email is valid"

def validate_username(username: str) -> tuple[bool, str]:
    """Validate username format"""
    import re
    
    if not username:
        return False, "Username is required"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 50:
        return False, "Username is too long"
    
    # Allow alphanumeric characters, underscores, and hyphens
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "Username can only contain letters, numbers, underscores, and hyphens"
    
    return True, "Username is valid"

def create_auth_response(user: 'User', token: str) -> Dict[str, Any]:
    """Create standardized auth response"""
    return {
        'success': True,
        'message': 'Authentication successful',
        'token': token,
        'user': user.to_dict(),
        'expires_in': int(JWT_EXPIRATION_DELTA.total_seconds())
    }

def create_error_response(message: str, status_code: int = 400) -> tuple[Dict[str, Any], int]:
    """Create standardized error response"""
    return {
        'success': False,
        'message': message,
        'error': True
    }, status_code

# In utils.py
def sanitize_input(text: str, max_length: int = None) -> str:
    """Sanitize user input"""
    if not isinstance(text, str):
        return ""
    
    text = text.strip()
    if max_length:
        text = text[:max_length]
    
    return text