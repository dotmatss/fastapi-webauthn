from sqlmodel import SQLModel, create_engine, Session
from urllib import parse  # <-- correct import

# Hardcoded connection string
DATABASE_URL = (
    "Driver={ODBC Driver 18 for SQL Server};"
    "Server=localhost\\SQLEXPRESS;"
    "Database=TodoDemoDb;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

# Encode for SQLAlchemy
params = parse.quote_plus(DATABASE_URL)

# Create engine
engine = create_engine(
    f"mssql+pyodbc:///?odbc_connect={params}",
    echo=True,
    fast_executemany=True
)

def get_session():
    """Yields a database session"""
    with Session(engine) as session:
        yield session
