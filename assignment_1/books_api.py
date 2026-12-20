import requests
import sqlite3 
from pathlib import Path    
BASE_DIR=Path(__file__).resolve().parent.parent
DB_PATH=BASE_DIR/"data"/"book.db"
API_URL="https://openlibrary.org/search.json"
def fetch_books():
    params={
        "q":"python programming",
        "fields":"key,title,author_name,first_publish_year", 
        "limit":10
    }
    response=requests.get(API_URL,params=params,timeout=30)
    response.raise_for_status()
    data=response.json()
    return data.get("docs", [])
def store_books(books):
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)
    connection=sqlite3.connect(DB_PATH)
    try:
        cursor=connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books(
            book_id TEXT PRIMARY KEY,
            title TEXT NOT NULL, author TEXT,
            publication_year INTEGER)""")
        for book in books:
            book_id=book.get("key")
            title=book.get("title")
            authors=book.get("author_name") or []
            author=", ".join(authors) or "UNKNOWN"
            year=book.get("first_publish_year")
            if not book_id or not title:
                continue
            cursor.execute("""
            INSERT OR REPLACE INTO books
            (book_id,title,author,publication_year)VALUES(?,?,?,?)
            """,(book_id,title,author,year))
        connection.commit()
    finally:
        connection.close()
def display_books():
    connection=sqlite3.connect(DB_PATH)
    try:
        cursor=connection.cursor()
        cursor.execute("""
            SELECT title,author,publication_year
            FROM books
            ORDER BY title""")  
        records=cursor.fetchall()
        print("\nBooks stored in the database")
        print("-" * 50)
        for index,book in enumerate(records,1):
            print(f"\nBook {index}")
            print("Title:",book[0])
            print("Author:",book[1])
            print("Publication Year:",book[2] if book[2] is not None else "UNKNOWN")
        print("\nTotal books stored:",len(records))
    finally:
        connection.close()
def main():
    try:
        print("Fetching books from Open Library API.....")
        books=fetch_books()
        if not books:
            print("No books found.")
            return
        print("Number of books retrieved:",len(books))
        store_books(books)
        print("Books stored successfully.")
        display_books()
    except requests.exceptions.RequestException as error:
        print("API error:",error)
    except sqlite3.Error as error:
        print("Database error:",error)
    except ValueError as error:
        print("Invalid data:",error)

if __name__== "__main__":
    main()


