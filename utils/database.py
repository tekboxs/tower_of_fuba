import sqlite3
import os

class Database:
    def __init__(self, db_path="scores.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                score INTEGER NOT NULL,
                wave INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
    
    def save_score(self, score, wave):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO scores (score, wave) VALUES (?, ?)
        ''', (score, wave))
        conn.commit()
        conn.close()
    
    def get_high_score(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT MAX(score) FROM scores
        ''')
        result = cursor.fetchone()
        conn.close()
        return result[0] if result[0] is not None else 0
    
    def get_high_wave(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT MAX(wave) FROM scores
        ''')
        result = cursor.fetchone()
        conn.close()
        return result[0] if result[0] is not None else 0

