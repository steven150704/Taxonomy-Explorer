from sqlmodel import Session, select
from database import Taxon, TaxonName, create_db_and_tables, engine

nodes_path = "data/small_nodes.dmp"
names_path = "data/small_names.dmp"

# parse 
def parse_dmp(path):
    rows = []
    with open(path) as f: # open file
        for line in f: #iterate through each line in the file
            # check if the line is empty, if so skip it
            if not line.strip(): # nothing to strip, skip the line
                continue
            rows.append(line.strip("\t|\n").split("\t|\t")) # strip whitespace and split by tab and pipe
    return rows # returns the rows as a list of lists

def load_taxa(nodes_path):
    taxons = []
    for field in parse_dmp(nodes_path): # iterate over each
        # assign fields to be loaded then stored
        taxon_id = field[0]
        parent_taxon_id = field[1]
        rank = field[2]

        if parent_taxon_id == taxon_id: # if the parent taxon id is the same as the taxon id, then it is a root node and has no parent, so set it to None
            parent_taxon_id = None

        taxons.append(Taxon(taxon_id = taxon_id, parent_taxon_id = parent_taxon_id, rank = rank)) # append taxon object to list with the fields assigned to the object
    with Session(engine) as session: 
        session.add_all(taxons) # add the whole list of taxons to the session
        session.commit()
    

def load_names(names_path):
    names = []
    for field in parse_dmp(names_path):
        taxon_id = field [0]
        name = field [1]
        unique_name = field [2]
        name_class = field [3]        

        names.append(TaxonName(taxon_id = taxon_id, name = name, unique_name = unique_name, name_class = name_class))

    with Session(engine) as session:
        session.add_all(names)
        session.commit()


def main():
    create_db_and_tables()
    with Session(engine) as session:
        first_taxon = session.exec(select(Taxon).limit(1)).first() # check if there is already a taxon in the database

        if first_taxon: # if there is a taxon, return
            return

    load_taxa(nodes_path)
    load_names(names_path)


if __name__ == "__main__":
    main()