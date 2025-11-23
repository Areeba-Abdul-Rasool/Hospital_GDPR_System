import sqlite3
import pandas as pd

def add_patient(name, contact, diagnosis, anon_name, anon_contact):
    """Add a new patient to the database"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    from datetime import datetime
    date_added = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute('''INSERT INTO patients (name, contact, diagnosis, anonymized_name, anonymized_contact, date_added) 
                 VALUES (?, ?, ?, ?, ?, ?)''', 
              (name, contact, diagnosis, anon_name, anon_contact, date_added))
    conn.commit()
    conn.close()

def fetch_patients():
    """Fetch all patients from the database"""
    conn = sqlite3.connect("database.db")
    df = pd.read_sql("SELECT * FROM patients", conn)
    conn.close()
    return df

def update_patient(patient_id, name, contact, diagnosis, anon_name, anon_contact):
    """Update an existing patient's information"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''UPDATE patients 
                 SET name=?, contact=?, diagnosis=?, anonymized_name=?, anonymized_contact=?
                 WHERE patient_id=?''', 
              (name, contact, diagnosis, anon_name, anon_contact, patient_id))
    conn.commit()
    conn.close()

def delete_patient(patient_id):
    """Delete a patient from the database"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM patients WHERE patient_id=?", (patient_id,))
    conn.commit()
    conn.close()

def get_patient_by_id(patient_id):
    """Get a specific patient by ID"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM patients WHERE patient_id=?", (patient_id,))
    patient = c.fetchone()
    conn.close()
    return patient