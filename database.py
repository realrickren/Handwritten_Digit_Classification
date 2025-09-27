import os
import sqlite3
import hashlib
from datetime import datetime

class Database:
    def __init__(self, db_path="digit_classification.db"):
        self.db_path = db_path
        self.initialize_db()
    
    def initialize_db(self):
        """Initialize database with required tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Create messages table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            image_path TEXT,
            prediction INTEGER,
            confidence REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')
        
        # Create replies table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            reply TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (message_id) REFERENCES messages (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        ''')
        
        # Insert default admin user if doesn't exist
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            hashed_password = self._hash_password("admin123")
            cursor.execute(
                "INSERT INTO users (username, password, is_admin) VALUES (?, ?, 1)",
                ("admin", hashed_password)
            )
        
        conn.commit()
        conn.close()
    
    def _hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password):
        """Register a new user"""
        try:
            hashed_password = self._hash_password(password)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # Username already exists
            return False
    
    def authenticate_user(self, username, password):
        """Authenticate a user and return user info if successful"""
        hashed_password = self._hash_password(password)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, is_admin FROM users WHERE username = ? AND password = ?",
            (username, hashed_password)
        )
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {"id": user[0], "username": user[1], "is_admin": user[2]}
        return None
    
    def get_all_users(self):
        """Return all users (for admin)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, is_admin, created_at FROM users")
        users = [{"id": row[0], "username": row[1], "is_admin": row[2], "created_at": row[3]} 
                for row in cursor.fetchall()]
        conn.close()
        return users
    
    def delete_user(self, user_id):
        """Delete a user (for admin)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ? AND username != 'admin'", (user_id,))
            conn.commit()
            conn.close()
            return True
        except:
            return False
    
    def add_message(self, user_id, message, image_path=None, prediction=None, confidence=None):
        """Add a message to the board"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (user_id, message, image_path, prediction, confidence) VALUES (?, ?, ?, ?, ?)",
                (user_id, message, image_path, prediction, confidence)
            )
            message_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return message_id
        except:
            return None
    
    def add_reply(self, message_id, user_id, reply):
        """Add a reply to a message"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO replies (message_id, user_id, reply) VALUES (?, ?, ?)",
                (message_id, user_id, reply)
            )
            conn.commit()
            conn.close()
            return True
        except:
            return False
    
    def get_messages_with_replies(self, user_id=None):
        """Get all messages with their replies"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if user_id is not None:
            cursor.execute("""
                SELECT m.id, m.message, m.image_path, m.prediction, m.confidence, m.created_at, 
                       u.username, u.id as user_id
                FROM messages m
                JOIN users u ON m.user_id = u.id
                WHERE m.user_id = ?
                ORDER BY m.created_at DESC
            """, (user_id,))
        else:
            cursor.execute("""
                SELECT m.id, m.message, m.image_path, m.prediction, m.confidence, m.created_at, 
                       u.username, u.id as user_id
                FROM messages m
                JOIN users u ON m.user_id = u.id
                ORDER BY m.created_at DESC
            """)
        
        messages = []
        for row in cursor.fetchall():
            message = dict(row)
            
            # Get replies for this message
            cursor.execute("""
                SELECT r.id, r.reply, r.created_at, u.username, u.id as user_id, u.is_admin
                FROM replies r
                JOIN users u ON r.user_id = u.id
                WHERE r.message_id = ?
                ORDER BY r.created_at ASC
            """, (message['id'],))
            
            replies = [dict(reply_row) for reply_row in cursor.fetchall()]
            message['replies'] = replies
            messages.append(message)
        
        conn.close()
        return messages
    
    def get_all_messages(self):
        """Get all messages with their admin replies in a simplified format"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT m.id, m.message as content, m.created_at as timestamp, 
                   u.username, u.id as user_id
            FROM messages m
            JOIN users u ON m.user_id = u.id
            ORDER BY m.created_at DESC
        """)
        
        messages = []
        for row in cursor.fetchall():
            message = dict(row)
            
            # Get admin replies for this message
            cursor.execute("""
                SELECT r.reply
                FROM replies r
                JOIN users u ON r.user_id = u.id
                WHERE r.message_id = ? AND u.is_admin = 1
                ORDER BY r.created_at ASC
                LIMIT 1
            """, (message['id'],))
            
            admin_reply = cursor.fetchone()
            message['reply'] = admin_reply['reply'] if admin_reply else None
            messages.append(message)
        
        conn.close()
        return messages
