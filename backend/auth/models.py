# auth/models.py
import sqlite3
import os
from datetime import datetime
from typing import Optional, Dict, Any

class User:
    def __init__(self, user_id: int = None, username: str = None, email: str = None, 
                 password_hash: str = None, created_at: str = None, last_login: str = None):
        self.id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at or datetime.now().isoformat()
        self.last_login = last_login
    
    @staticmethod
    def get_db_connection():
        """Get database connection for auth operations"""
        db_path = os.path.join(os.path.dirname(__file__), '..', 'farm_auth.db')
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access to rows
        return conn
    
    @classmethod
    def create(cls, username: str, email: str, password_hash: str) -> 'User':
        """Create a new user in the database"""
        conn = cls.get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, created_at)
                VALUES (?, ?, ?, ?)
            ''', (username, email, password_hash, datetime.now().isoformat()))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            return cls(
                user_id=user_id,
                username=username,
                email=email,
                password_hash=password_hash
            )
        
        except sqlite3.IntegrityError as e:
            conn.rollback()
            if 'username' in str(e):
                raise ValueError("Username already exists")
            elif 'email' in str(e):
                raise ValueError("Email already exists")
            else:
                raise ValueError("User creation failed")
        
        except Exception as e:
            conn.rollback()
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
    
    @classmethod
    def get_by_username(cls, username: str) -> Optional['User']:
        """Get user by username"""
        conn = cls.get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, username, email, password_hash, created_at, last_login
                FROM users WHERE username = ?
            ''', (username,))
            
            row = cursor.fetchone()
            if row:
                return cls(
                    user_id=row['id'],
                    username=row['username'],
                    email=row['email'],
                    password_hash=row['password_hash'],
                    created_at=row['created_at'],
                    last_login=row['last_login']
                )
            return None
            
        except Exception as e:
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
    
    @classmethod
    def get_by_email(cls, email: str) -> Optional['User']:
        """Get user by email"""
        conn = cls.get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, username, email, password_hash, created_at, last_login
                FROM users WHERE email = ?
            ''', (email,))
            
            row = cursor.fetchone()
            if row:
                return cls(
                    user_id=row['id'],
                    username=row['username'],
                    email=row['email'],
                    password_hash=row['password_hash'],
                    created_at=row['created_at'],
                    last_login=row['last_login']
                )
            return None
            
        except Exception as e:
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
    
    @classmethod
    def get_by_id(cls, user_id: int) -> Optional['User']:
        """Get user by ID"""
        conn = cls.get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, username, email, password_hash, created_at, last_login
                FROM users WHERE id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            if row:
                return cls(
                    user_id=row['id'],
                    username=row['username'],
                    email=row['email'],
                    password_hash=row['password_hash'],
                    created_at=row['created_at'],
                    last_login=row['last_login']
                )
            return None
            
        except Exception as e:
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
    
    def update_last_login(self) -> None:
        """Update the user's last login timestamp"""
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            current_time = datetime.now().isoformat()
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (current_time, self.id))
            
            conn.commit()
            self.last_login = current_time
            
        except Exception as e:
            conn.rollback()
            raise Exception(f"Database error: {str(e)}")
        
        finally:
            conn.close()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary (exclude password hash)"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at,
            'last_login': self.last_login
        }

def init_auth_db():
    """Initialize the authentication database"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'farm_auth.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at DATETIME NOT NULL,
                last_login DATETIME NULL,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        
        conn.commit()
        print("Auth database initialized successfully")
        
    except Exception as e:
        conn.rollback()
        print(f"Error initializing auth database: {e}")
        raise
    
    finally:
        conn.close()