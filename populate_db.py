import sys
from database import Taxon, TaxonName, create_db_and_tables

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

# figure out how to properly import session, from database module or as a new module
def load_taxa(nodes_path):
    taxons = []
    for field in parse_dmp(nodes_path): # iterate over each
        # assign fields to be loaded then stored
        taxon_id = field[0]
        parent_taxon_id = field[1]
        rank = field[2]

        taxons.append(Taxon(taxon_id = taxon_id, parent_taxon_id = parent_taxon_id, rank = rank)) # append taxon object to list with the fields assigned to the object
    with Session(engine) as session: 
        session.add_all(taxons) # add the whole list of taxons to the session
        session.commit()
    

# same thing but different fields and additional row (just dont assign it to anything)
def load_names(names_path):
    names = []
    for field in parse_dmp(names_path):
        taxon_id = field [0]
        name = field [1]
        name_class = field [3]        

        names.append(TaxonName(taxon_id = taxon_id, name = name, name_class = name_class))

    with Session(engine) as session:
        session.add_all(names)
        session.commit()

def main():
    create_db_and_tables()
    ###################
    'is there a way that I can check if the db is already made/populated?'
    ###################
    load_taxa(nodes_path)
    load_names(names_path)
