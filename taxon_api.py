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

# helper function to get the search condition based on the mode and keyword
def get_search_condition(keyword, mode):
    column = TaxonName.name # serach name column
    if mode == "contains": # if the mode is contains, return the column contains the keyword
        return column.contains(keyword, autoescape=True) # return condition that references the column
    elif mode == "starts_with":  # if the mode is starts_with, return the column starts with the keyword
        return column.startswith(keyword, autoescape=True)
    else: # if the mode is ends_with, return the column ends with the keyword
        return column.endswith(keyword, autoescape=True)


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


@app.get("/search")
def search_names(keyword: str, mode: str = 'Contains', page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100), session: Session = Depends(get_session)):

    # raise error if mode is not one of the three options, however it should be because will be a dropdown menu in the front end
    mode = mode.lower() # remove case sensitivity
    if mode not in ("contains", "starts_with", "ends_with"):
        raise HTTPException(
            status_code=400,
            detail="mode must be 'contains', 'starts_with', or 'ends_with'",
        )

    # find the search condition based on the mode and keyword
    condition = get_search_condition(keyword, mode)

    # total matches, used for counter on page
    total = len(session.exec(select(TaxonName).where(condition)).all())

    # only the rows for the requested page
    rows = session.exec(
        select(TaxonName).where(condition).order_by(TaxonName.name, TaxonName.id).offset((page - 1) * per_page).limit(per_page)
    ).all() # take into account per page and page number to return the correct rows

    results = [{"taxon_id": row.taxon_id, "name": row.name, "name_class": row.name_class} for row in rows]

    return {
            "keyword": keyword,
            "mode": mode,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": math.ceil(total / per_page),
            "results": results
        }
