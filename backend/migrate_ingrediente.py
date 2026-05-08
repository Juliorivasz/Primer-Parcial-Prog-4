from database import engine
from sqlmodel import Session, text

SQL1 = "ALTER TABLE ingrediente ADD COLUMN IF NOT EXISTS cantidad DOUBLE PRECISION NOT NULL DEFAULT 0.0"
SQL2 = "ALTER TABLE ingrediente ADD COLUMN IF NOT EXISTS unidad_medida VARCHAR(20) NOT NULL DEFAULT 'unidad'"

with Session(engine) as s:
    try:
        s.exec(text(SQL1))
        s.exec(text(SQL2))
        s.commit()
        print("Migracion OK")
    except Exception as e:
        print("Error:", e)
