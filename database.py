import sqlite3
from pathlib import Path
DB=Path(__file__).parent/"dayflow.db"
def get_db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON"); return c
def init_db():
 c=get_db()
 c.executescript("""
 CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,title TEXT NOT NULL,description TEXT DEFAULT '',category TEXT DEFAULT 'personal',priority TEXT DEFAULT 'medium',due_date TEXT,estimated_minutes INTEGER DEFAULT 60,actual_minutes INTEGER,energy TEXT DEFAULT 'medium',status TEXT DEFAULT 'planned',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,title TEXT,event_date TEXT,start_time TEXT,end_time TEXT,event_type TEXT DEFAULT 'personal',locked INTEGER DEFAULT 0,notes TEXT DEFAULT '');
 CREATE TABLE IF NOT EXISTS habits(id INTEGER PRIMARY KEY,name TEXT,category TEXT,target_per_week INTEGER DEFAULT 5,description TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS habit_logs(id INTEGER PRIMARY KEY,habit_id INTEGER,log_date TEXT,note TEXT DEFAULT '',UNIQUE(habit_id,log_date),FOREIGN KEY(habit_id) REFERENCES habits(id) ON DELETE CASCADE);
 CREATE TABLE IF NOT EXISTS goals(id INTEGER PRIMARY KEY,title TEXT,description TEXT DEFAULT '',target_date TEXT,progress INTEGER DEFAULT 0,category TEXT DEFAULT 'personal',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY,name TEXT,description TEXT DEFAULT '',category TEXT DEFAULT 'personal',status TEXT DEFAULT 'active',due_date TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY,name TEXT,company TEXT DEFAULT '',email TEXT DEFAULT '',phone TEXT DEFAULT '',status TEXT DEFAULT 'lead',notes TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY,title TEXT,kind TEXT,amount REAL,tx_date TEXT,category TEXT DEFAULT 'other',business_name TEXT DEFAULT '');
 CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,title TEXT,body TEXT DEFAULT '',tags TEXT DEFAULT '',updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS focus_sessions(id INTEGER PRIMARY KEY,label TEXT,duration_minutes INTEGER,completed INTEGER DEFAULT 1,session_date TEXT);
 """); c.commit(); c.close()
