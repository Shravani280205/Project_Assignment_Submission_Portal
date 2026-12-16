
# import mysql.connector

# def get_db():

#     db = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="YOUR_MYSQL_PASSWORD",
#         database="mca_studio"
#     )

#     return db


import mysql.connector

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="mca_studio"
        )

        return connection

    except mysql.connector.Error as e:
        print("MySQL Connection Error:", e)
        return None
