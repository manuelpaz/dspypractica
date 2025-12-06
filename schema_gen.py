import sqlite3
import random
import os

def generate_schema(db_path="dummy.db", num_tables=20):
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    common_columns = ["id INTEGER PRIMARY KEY", "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP", "updated_at TIMESTAMP"]
    column_types = ["TEXT", "INTEGER", "REAL", "BOOLEAN"]
    
    prefixes = ["users", "products", "orders", "inventory", "logs", "payments", "shipping", "customers", "vendors", "analytics"]
    suffixes = ["details", "history", "settings", "meta", "logs", "transactions", "items", "profiles", "stats", "data"]

    generated_tables = []

    for i in range(num_tables):
        # Generate table name
        if i < len(prefixes):
            table_name = prefixes[i]
        else:
            prefix = random.choice(prefixes)
            suffix = random.choice(suffixes)
            table_name = f"{prefix}_{suffix}_{i}"
        
        # Avoid duplicates
        while table_name in generated_tables:
             table_name = f"{table_name}_{random.randint(1, 1000)}"
        
        generated_tables.append(table_name)

        # Generate columns
        num_cols = random.randint(3, 10)
        columns = common_columns.copy()
        for j in range(num_cols):
            col_name = f"col_{j}_{random.choice(['a', 'b', 'c', 'd'])}"
            col_type = random.choice(column_types)
            columns.append(f"{col_name} {col_type}")
        
        create_stmt = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(columns)});"
        cursor.execute(create_stmt)
        print(f"Created table: {table_name}")

        # Populate with dummy data
        for _ in range(random.randint(5, 20)): # Insert 5-20 rows per table
            values = []
            for col_def in columns:
                parts = col_def.split()
                col_name = parts[0]
                col_type = parts[1]
                
                if "PRIMARY KEY" in col_def:
                    values.append("NULL")
                elif "CURRENT_TIMESTAMP" in col_def:
                     values.append("CURRENT_TIMESTAMP")
                elif col_type == "INTEGER":
                    values.append(str(random.randint(1, 1000)))
                elif col_type == "REAL":
                    values.append(str(round(random.uniform(10.0, 500.0), 2)))
                elif col_type == "BOOLEAN":
                    values.append(str(random.choice([0, 1])))
                else: # TEXT or TIMESTAMP without default
                    values.append(f"'{random.choice(['foo', 'bar', 'baz', 'qux', 'test', 'demo'])} {random.randint(1, 100)}'")
            
            insert_stmt = f"INSERT INTO {table_name} VALUES ({', '.join(values)});"
            cursor.execute(insert_stmt)
        print(f"Populated table: {table_name}")

    conn.commit()
    conn.close()
    print(f"Successfully created {num_tables} tables in {db_path}")

if __name__ == "__main__":
    generate_schema()
