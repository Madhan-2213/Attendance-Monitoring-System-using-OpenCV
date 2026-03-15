import pickle
import os
import numpy as np
import csv          
import datetime    
import time         
from config import DB_PATH, get_log_path_for_date, ATTENDANCE_COOLDOWN 


class Database:
    def __init__(self):
        self.db_path = DB_PATH
        self.data = self.load_db()

    def load_db(self):
        """Loads embeddings, names, and register numbers from the pickle file."""
        if os.path.exists(self.db_path):
            with open(self.db_path, 'rb') as f:
                data = pickle.load(f)
    
            if 'register_numbers' not in data:
                data['register_numbers'] = [''] * len(data['names'])
            print(f"Database Loaded: {len(data['names'])} students found.")
            return data
        else:
            print("No existing database found. Creating new one.")
            return {'names': [], 'embeddings': [], 'register_numbers': []}

    def add_student(self, name, embedding, register_number=''):
        """Adds a new student with register number and saves to disk."""
        self.data['names'].append(name)
        self.data['embeddings'].append(embedding)
        self.data['register_numbers'].append(register_number)
        self.save_db()
        print(f"Success: {name} (Reg: {register_number}) added to database.")

    def save_db(self):
        """Writes data to disk."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, 'wb') as f:
            pickle.dump(self.data, f)
        print("Database Saved.")
        
    def get_known_data(self):
        """Returns lists suitable for comparison."""
        return self.data['names'], self.data['embeddings'], self.data.get('register_numbers', [''] * len(self.data['names']))


class AttendanceManager:
    def __init__(self):
        # Rotate log files daily at midnight
        self.current_date = datetime.date.today()
        self.log_path = get_log_path_for_date()
        self.cooldowns = {}
        self.create_log_file()

    def _rotate_log_if_needed(self):
        """If the date has changed since last logging, switch to a new daily log file."""
        today = datetime.date.today()
        if today != self.current_date:
            self.current_date = today
            self.log_path = get_log_path_for_date()
            self.cooldowns.clear()
            self.create_log_file()

    def create_log_file(self):
        """Creates the CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.log_path):
            with open(self.log_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Time", "Date", "Status"])
            print(f"Created new attendance log: {self.log_path}")

    def mark_attendance(self, name):
        """
        Returns:
        - "Marked": If successfully saved.
        - "Already Marked": If recently saved (cooldown).
        """
        # Rotate the log file at midnight so each day gets its own log file.
        self._rotate_log_if_needed()

        now = time.time()

        if name in self.cooldowns:
            last_time = self.cooldowns[name]
            if now - last_time < ATTENDANCE_COOLDOWN:
                return "Already Marked"

        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        date_stamp = datetime.datetime.now().strftime("%Y-%m-%d")

        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)

        with open(self.log_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, timestamp, date_stamp, "Present"])

        self.cooldowns[name] = now
        print(f"Attendance Logged: {name} at {timestamp}")
        return "Marked"
    
    
    
    def delete_student(self, name):
        """Removes a student and their embedding from the database."""
        if name in self.data['names']:
            index = self.data['names'].index(name)
            
            self.data['names'].pop(index)
            self.data['embeddings'].pop(index)
            
            self.save_db()
            print(f"Deleted {name} from database.")
            return True
        return False