import os
import chromadb
import google.generativeai as genai
from chromadb.utils import embedding_functions
import sqlite3

# Configure Gemini
def configure_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment variables")
    genai.configure(api_key=api_key)

class RAGModule:
    def __init__(self, db_path="northwind_small.sqlite", collection_name="northwind_schemas"):
        self.db_path = db_path
        self.chroma_client = chromadb.Client()
        
        # Use default embedding function (all-MiniLM-L6-v2) which runs locally
        # This avoids Gemini API rate limits for embeddings
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name
        )
        
        self.index_schemas()

    def index_schemas(self):
        """Reads all table schemas from SQLite and indexes them in ChromaDB."""
        if self.collection.count() > 0:
            print("Schemas already indexed.")
            return

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        documents = []
        metadatas = []
        ids = []
        
        for table in tables:
            table_name = table[0]
            # Get table info (columns)
            cursor.execute(f"PRAGMA table_info([{table_name}])")
            columns = cursor.fetchall()
            
            # Format schema string
            schema_str = f"Table: {table_name}\nColumns:\n"
            for col in columns:
                # col[1] is name, col[2] is type
                schema_str += f"- {col[1]} ({col[2]})\n"
            
            documents.append(schema_str)
            metadatas.append({"table_name": table_name})
            ids.append(table_name)
            
        conn.close()
        
        if documents:
            print(f"Indexing {len(documents)} tables...")
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print("Indexing complete.")

    def retrieve_relevant_tables(self, query, n_results=5):
        """Retrieves the most relevant table schemas for a given query."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # results['documents'] is a list of lists
        return results['documents'][0]
