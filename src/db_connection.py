# ==================================================
#  MYSQL DATABASE CONNECTION
# ==================================================

# STEP 1: IMPORT REQUIRED LIBRARY

import mysql.connector

from mysql.connector import Error


# ==================================================
# STEP 2: DATABASE CONFIGURATION
# ==================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "finopsflow",
    "port": 3306
}


# ==================================================
# STEP 3: CREATE DATABASE CONNECTION FUNCTION
# ==================================================

def create_connection():

    try:

        connection = mysql.connector.connect(
            **DB_CONFIG
        )

        if connection.is_connected():

            print("MySQL database connected successfully!")

            return connection

    except Error as e:

        print("Error while connecting to MySQL:", e)

        return None


# ==================================================
# STEP 4: TEST DATABASE CONNECTION
# ==================================================

if __name__ == "__main__":

    connection = create_connection()

    if connection is not None:

        print("Connected Database:", connection.database)

        connection.close()

        print("MySQL connection closed successfully.")

    else:

        print("Database connection failed.")
