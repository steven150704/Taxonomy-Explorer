# Taxonomy Browser

A web application for searching and browsing NCBI taxonomy data. Final project for BINF6200 (Bioinformatics Programming).

## Overview

The app has three layers:

- **Database (SQLModel + SQLite):** Two tables, `Taxon` and `TaxonName`, built from simplified versions of the NCBI taxonomy files `nodes.dmp` and `names.dmp`.
  - `Taxon` holds the taxon ID, parent taxon ID (a self-referential foreign key), and rank.
  - `TaxonName` holds every name for a taxon (scientific name, common names, synonyms, etc.) along with its name class.
- **API (FastAPI):** A REST API that reads from the database.
  - `GET /taxa` returns a taxon's rank, scientific name, all names, parent, and children. Returns 404 if the taxon is not found.
  - `GET /search` returns a paginated list of matching names. `mode` is `contains`, `starts_with`, or `ends_with`.
- **Frontend (Dash):** An app that calls the API and displays the results.
  - **Landing page:** keyword box, search mode dropdown, and a search button.
  - **Search results page:** table of results with clickable taxon IDs, Previous/Next links, and a total/page counter.
  - **Taxon details page:** rank, parent link, children table, names table, and a "Back to Search Results" link that keeps the original search.

## Setup

Developed with Python 3.14.

1. Open a terminal in the project folder.
2. Create and activate a virtual environment.

   macOS / Linux:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   Windows:

   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install all of the dependencies at once using `requirements.txt` (dash, requests, fastapi, uvicorn[standard], sqlmodel):

   ```
   pip install -r requirements.txt
   ```

4. Database: this project includes a **pre-built `taxonomy.db`**, so you can skip straight to "Running the Application" below. To generate your own instead, delete it and run the population script, which reads `data/small_nodes.dmp` and `data/small_names.dmp` and creates a new `taxonomy.db`:

   The script only loads data into an empty database, so the old `taxonomy.db` must be deleted first. Otherwise it does nothing.

   macOS / Linux:

   ```
   rm taxonomy.db
   python populate_db.py
   ```

   Windows:

   ```
   del taxonomy.db
   python populate_db.py
   ```


   To read different input files, change the file paths in the variables `nodes_path` and `names_path` on lines 4 and 5 of `populate_db.py`. The new files must use the same format as `small_nodes.dmp` and `small_names.dmp`. For more information, see `data/database_help.txt`.

## Running the Application

The API and the frontend run as two separate processes, so use two terminals (with the virtual environment activated in both). Start the API first.

**Terminal 1: API**

```
uvicorn taxon_api:app --port 8080
```

The API runs at http://localhost:8080. Interactive API docs can be viewed at http://localhost:8080/docs.

**Terminal 2: Dash frontend**

```
python dash-app.py
```

Open http://127.0.0.1:8050 in a browser.

The frontend expects the API at `http://localhost:8080` (set by `API_BASE` at the top of `dash-app.py`).

## Folder Structure

```
.
├── README.md             # This file
├── requirements.txt      # Python dependencies
├── database.py           # SQLModel tables (Taxon, TaxonName) and engine setup
├── populate_db.py        # Parses the .dmp files and fills the database
├── taxon_api.py          # FastAPI app (/taxa and /search endpoints)
├── dash-app.py           # Dash frontend (landing, results, and details pages)
├── taxonomy.db           # Pre-built SQLite database (can be regenerated with populate_db.py)
└── data/
    ├── small_nodes.dmp   # Simplified nodes.dmp used to populate Taxon
    ├── small_names.dmp   # Simplified names.dmp used to populate TaxonName
    ├── names.dmp         # Full names file (not used currently by populate_db.py)
    └── database_help.txt # Notes on how the .dmp columns map to the tables
```
