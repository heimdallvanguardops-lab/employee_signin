#!/usr/bin/env python3
"""
Simple database query tool for Project Atlas
Usage: python query_db.py
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv(Path(__file__).parent / ".env")

from db import fetch_all, fetch_one

def list_tables():
    """List all tables in the database"""
    tables = fetch_all("""
        SELECT schemaname, tablename 
        FROM pg_tables 
        WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
        ORDER BY schemaname, tablename
    """)
    
    print("\n" + "="*60)
    print("AVAILABLE TABLES")
    print("="*60)
    
    current_schema = None
    for table in tables:
        schema = table['schemaname']
        name = table['tablename']
        
        if schema != current_schema:
            print(f"\n[{schema}]")
            current_schema = schema
        
        print(f"  • {name}")
    
    print("\n" + "="*60)

def query_table(table_name):
    """Query a specific table"""
    try:
        results = fetch_all(f"SELECT * FROM {table_name} LIMIT 20")
        
        if not results:
            print(f"\n✗ No data in {table_name}")
            return
        
        print(f"\n{'='*80}")
        print(f"TABLE: {table_name} ({len(results)} rows shown, max 20)")
        print(f"{'='*80}\n")
        
        # Print headers
        headers = list(results[0].keys())
        print(" | ".join(f"{h:20}" for h in headers))
        print("-" * (25 * len(headers)))
        
        # Print rows
        for row in results:
            print(" | ".join(f"{str(v)[:20]:20}" for v in row.values()))
        
        print(f"\n✓ Displayed {len(results)} rows")
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")

def custom_query():
    """Run custom SQL query"""
    print("\nEnter SQL query (type 'back' to return to menu):")
    query = input("SQL> ").strip()
    
    if query.lower() == 'back':
        return
    
    try:
        results = fetch_all(query)
        
        if not results:
            print("\n✗ No results")
            return
        
        print(f"\n{'='*80}")
        print(f"QUERY RESULTS: {len(results)} rows")
        print(f"{'='*80}\n")
        
        headers = list(results[0].keys())
        print(" | ".join(f"{h:25}" for h in headers))
        print("-" * (30 * len(headers)))
        
        for row in results[:50]:  # Max 50 rows
            print(" | ".join(f"{str(v)[:25]:25}" for v in row.values()))
        
        if len(results) > 50:
            print(f"\n... and {len(results) - 50} more rows")
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")

def main():
    print("\n")
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║          PROJECT ATLAS - DATABASE QUERY TOOL                  ║")
    print("║                    hvo-eims (PostgreSQL)                      ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    
    while True:
        print("\n" + "─"*60)
        print("MENU:")
        print("  1. List all tables")
        print("  2. Query a table")
        print("  3. Run custom SQL")
        print("  4. Exit")
        print("─"*60)
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            list_tables()
        
        elif choice == "2":
            print("\nEnter table name (e.g., 'public.employees' or 'workforce.employees'):")
            table = input("Table> ").strip()
            if table:
                query_table(table)
        
        elif choice == "3":
            custom_query()
        
        elif choice == "4":
            print("\n✓ Goodbye!")
            break
        
        else:
            print("\n✗ Invalid choice")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Exited")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)
