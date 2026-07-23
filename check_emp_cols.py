from db import fetch_all

cols = fetch_all("""SELECT column_name, data_type FROM information_schema.columns 
                     WHERE table_schema='hvo' AND table_name='employees' 
                     ORDER BY ordinal_position""", ())
for col in cols:
    print(f"{col['column_name']}: {col['data_type']}")
