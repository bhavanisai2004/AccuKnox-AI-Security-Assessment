import csv 
import sqlite3 
from pathlib import Path 
BASE_DIR=Path(__file__).resolve().parent.parent
CSV_PATH=BASE_DIR/"data"/"users.csv"
DB_PATH=BASE_DIR/"data"/"users.db"
def import_users():
    connection=sqlite3.connect(DB_PATH)
    try:
        cursor=connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL)""")
        with open(CSV_PATH,"r",encoding="utf-8-sig") as file:
            reader=csv.DictReader(file)
            if not reader.fieldnames or not {"name","email"}.issubset(reader.fieldnames):
                raise ValueError("CSV must contain name and email columns.")
            count =0
            for row in reader:
                name=(row.get("name") or "").strip()
                email=(row.get("email")or "").strip()
                if not name or not email:
                    continue
                cursor.execute(""" 
                    INSERT OR IGNORE INTO users (name,email) VALUES(?,?)""",(name,email))
                count+=cursor.rowcount
            connection.commit()
            print("CSV data imported successfully.")
            print("New users inserted:",count)
    finally:
        connection.close()
def display_users():
    connection=sqlite3.connect(DB_PATH)
    try:
        cursor=connection.cursor()
        cursor.execute("""
        SELECT id,name,email from users ORDER BY id""")
        records=cursor.fetchall()
        print("\n Users stored in the database")
        print("-"*50)
        for user in records:
            print("\nUser ID :",user[0])
            print("Name:",user[1])
            print("Email:",user[2])
        print("\nTotal users stored:",len(records))
    finally:
        connection.close()
def main():
    try:
        print("Reading user information from CSV file....")
        import_users()
        display_users()
    except FileNotFoundError:
        print("CSV file not found:",CSV_PATH)
    except sqlite3.Error as error:
        print("Database error:",error)
    except ValueError as error:
        print("Invalid CSV data:",error)
if __name__=="__main__":
    main()

    

