from sqlalchemy import create_engine, text

DATABASE_URL="postgresql+psycopg2://postgres:TSLc5009dAbm4@localhost:5432/inventory_db"

engine=create_engine(DATABASE_URL)

with engine.connect() as conn:
    result=conn.execute(text("SELECT * FROM products"))
    for row in result:
        print(row)