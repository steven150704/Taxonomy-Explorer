import math
from fastapi import FastAPI, HTTPException, Depends, Query
from sqlmodel import Session, select
from database import engine, Taxon, TaxonName


app = FastAPI()


# data already populated/loaded
def get_session():
    with Session(engine) as session:
        yield session

# obtain scientific name for that taxon
# used as a helper function
def get_scientific_name(session: Session, taxon_id: int):
    row = session.exec(
        select(TaxonName).where(
            TaxonName.taxon_id == taxon_id,
            TaxonName.name_class == "scientific name",
        )  
    ).first()
    if row:
        return row.name
    else:
        return None

def get_names(session, tax_id):
    names = session.exec(
            select(TaxonName).where(TaxonName.taxon_id == tax_id)
        ).all() # return all matching rows

    # return the list of names for that taxon
    return [{ "name": name.name, "name_class": name.name_class} for name in names] # for each name in names list, create new list containing dict with name and the class

def get_parent_taxon(session, taxon):
    if taxon.parent_taxon_id is None:
        return None

    parent_taxon = session.get(Taxon, taxon.parent_taxon_id)
    if parent_taxon is None:
        return None

    scientific_name = get_scientific_name(session, parent_taxon.taxon_id)
    return {
        "taxon_id": parent_taxon.taxon_id,
        "scientific_name": scientific_name
    }

def get_children_taxa(session, taxon_id):
    children = session.exec(
        select(Taxon).where(Taxon.parent_taxon_id == taxon_id)
    ).all() # return all matching rows

    children_list = [{"taxon_id": child.taxon_id, "rank": child.rank, "scientific_name": get_scientific_name(session, child.taxon_id)} for child in children]
    return children_list
    
@app.get('/taxa')
def get_taxon(tax_id: int,session: Session = Depends(get_session)):

    # obtain specified taxon
    taxon = session.get(Taxon, tax_id) 
    if not taxon:
        raise HTTPException(status_code=404, detail="Taxon not found")
    
    # return the id/rank/scientific name/names for that taxon/children taxa for that taxon
    return {
        "taxon_id": taxon.taxon_id,
        "rank": taxon.rank,
        "scientific_name": get_scientific_name(session, tax_id),
        "names": get_names(session, tax_id),
        "parent": get_parent_taxon(session, taxon),
        "children": get_children_taxa(session, tax_id),
    }


