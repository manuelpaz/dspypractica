import os
import re
import dspy
import sqlite3
from dotenv import load_dotenv
from rag_modules import RAGModule, configure_gemini
from dspy_modules import SQLGenerator

# Load environment variables
load_dotenv()

def main():
    print("Initializing Natural Language to SQL Application...")
    
    # Configure Gemini
    try:
        configure_gemini()
    except ValueError as e:
        print(f"Error: {e}")
        print("Please set GOOGLE_API_KEY in .env file.")
        return

    # Initialize DSPy with Gemini
    try:
        # Using gemini-pro-latest as it is explicitly listed in available models
        gemini_lm = dspy.LM(model='gemini/gemini-pro-latest', api_key=os.getenv("GOOGLE_API_KEY"))
        dspy.settings.configure(lm=gemini_lm)
    except Exception as e:
        print(f"Failed to initialize DSPy with Gemini: {e}")
        return

    # Initialize RAG Module
    print("Initializing RAG System (indexing schemas)...")
    rag = RAGModule(db_path="northwind_small.sqlite", collection_name="northwind_schemas")
    print("RAG System ready.")

    # Initialize SQL Generator
    sql_generator = SQLGenerator()

    print("\n--- NL to SQL CLI ---")
    print("Type 'exit' or 'quit' to stop.")

    while True:
        query = input("\nEnter your query: ")
        if query.lower() in ['exit', 'quit']:
            break

        # 1. Retrieve relevant context
        print("Retrieving relevant tables...")
        relevant_schemas = rag.retrieve_relevant_tables(query)
        context_str = "\n\n".join(relevant_schemas)
        print(f"Context found ({len(relevant_schemas)} tables).")

        # 2. Generate SQL
        print("Generating SQL...")
        try:
            prediction = sql_generator(context=context_str, question=query)
            generated_sql = prediction.sql_query
            
            # Clean up markdown code blocks if present
            generated_sql = re.sub(r'```sql\s*', '', generated_sql, flags=re.IGNORECASE)
            generated_sql = re.sub(r'```', '', generated_sql).strip()
            
            print(f"\nGenerated SQL:\n{generated_sql}")
            
            # 3. Execute SQL (Optional, for verification)
            execute = input("Execute this query? (y/n): ")
            if execute.lower() == 'y':
                try:
                    conn = sqlite3.connect("northwind_small.sqlite")
                    cursor = conn.cursor()
                    cursor.execute(generated_sql)
                    results = cursor.fetchall()
                    print("\nResults:")
                    for row in results:
                        print(row)
                    conn.close()
                except Exception as db_err:
                    print(f"Database Error: {db_err}")

        except Exception as e:
            print(f"Error generating SQL: {e}")

if __name__ == "__main__":
    main()
