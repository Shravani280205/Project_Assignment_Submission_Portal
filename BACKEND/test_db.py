
from database import get_db_connection

db = get_db_connection()

if db and db.is_connected():
    print("Database Connected Successfully!")

    cursor = db.cursor()
    cursor.execute("SHOW TABLES")

    for table in cursor.fetchall():
        print(table)

    cursor.close()
    db.close()
else:
    print("Database Connection Failed!")
