import mysql.connector
import sqlite3

# Step 1: Connect to MySQL Database
mysql_connection = mysql.connector.connect(
    host="localhost",        # Your MySQL host
    user="root",             # Your MySQL username
    password="gps#1!flask$",     # Your MySQL password
    database="gps_flask" # Your MySQL database
)


mysql_cursor = mysql_connection.cursor()

# Step 2: Retrieve all table names from the MySQL database
mysql_cursor.execute("SHOW TABLES")
tables = [table[0] for table in mysql_cursor.fetchall()]

# Step 3: Create SQLite database
sqlite_connection = sqlite3.connect("database.db")  # Creates SQLite .db file
sqlite_cursor = sqlite_connection.cursor()

# Step 4: Copy each table
for table_name in tables:
    print(f"Processing table: {table_name}")
    
    # Get table schema and data from MySQL
    mysql_cursor.execute(f"DESCRIBE {table_name}")
    columns = [desc[0] for desc in mysql_cursor.fetchall()]
    
    mysql_cursor.execute(f"SELECT * FROM {table_name}")
    rows = mysql_cursor.fetchall()
    
    # Create table in SQLite
    column_definitions = ", ".join([f"{col} TEXT" for col in columns])  # Adjust types as needed
    sqlite_cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({column_definitions})")
    
    # Insert data into SQLite
    placeholders = ", ".join(["?"] * len(columns))
    sqlite_cursor.executemany(
        f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})", 
        rows
    )
    print(f"Table {table_name} copied successfully!")

# Commit and close connections
sqlite_connection.commit()
mysql_cursor.close()
mysql_connection.close()
sqlite_cursor.close()
sqlite_connection.close()

print("All tables have been successfully copied to database.db!")