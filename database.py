from sqlmodel import Field, select, Session, SQLModel, create_engine

class Taxon(SQLModel, table=True):
    taxon_id : int | None = Field(default=None, primary_key=True)
    parent_taxon_id : int | None = Field(default=None, foreign_key="taxon.taxon_id") # point to the parent to be refrence
    rank : str

class TaxonName(SQLModel, table=True):
    id : int | None = Field(default=None, primary_key=True)
    taxon_id : int | None = Field(default=None, foreign_key="taxon.taxon_id")
    name : str
    unique_name : str
    name_class : str

sqlite_file_name = "taxonomy.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=True) # object to connect to the database

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)