"""Small helper to add first_name/last_name columns to existing SQLite DB if they don't exist.

Run this with the virtual environment active and while the Flask app is stopped:

python migrate_add_user_patient_names.py

This script is intentionally simple and only targets SQLite (the default). If you use a different DB, use Alembic/Flask-Migrate.
"""
import sqlite3
import os

DB_PATH = os.environ.get('DATABASE_URL', 'hospital.db')
if DB_PATH.startswith('sqlite:///'):
    DB_PATH = DB_PATH.replace('sqlite:///', '')

if not os.path.exists(DB_PATH):
    print(f"Database file {DB_PATH} not found. Make sure your DB exists.")
    raise SystemExit(1)

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

# Utility to check column exists
def column_exists(table, column):
    cur.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cur.fetchall()]
    return column in cols

changes = []
# User table
if not column_exists('user', 'first_name'):
    cur.execute("ALTER TABLE user ADD COLUMN first_name VARCHAR(80)")
    changes.append('user.first_name')
if not column_exists('user', 'last_name'):
    cur.execute("ALTER TABLE user ADD COLUMN last_name VARCHAR(80)")
    changes.append('user.last_name')

# Patient table
if not column_exists('patient', 'first_name'):
    cur.execute("ALTER TABLE patient ADD COLUMN first_name VARCHAR(80)")
    changes.append('patient.first_name')
if not column_exists('patient', 'last_name'):
    cur.execute("ALTER TABLE patient ADD COLUMN last_name VARCHAR(80)")
    changes.append('patient.last_name')

con.commit()
con.close()

if changes:
    print('Added columns: ' + ', '.join(changes))
else:
    print('No changes needed. Columns already exist.')
