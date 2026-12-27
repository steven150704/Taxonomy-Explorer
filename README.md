# Taxonomy Explorer

Taxonomy Explorer is a full-stack web application for searching and navigating taxonomic data from the NCBI Taxonomy database. Users can search organism names, browse paginated matches, and explore relationships between taxa by navigating to parent and child taxa.

This project was developed as the final project for BINF 6200 (Bioinformatics Programming) at Northeastern University. It uses a deliberately small subset of NCBI Taxonomy data to demonstrate database design, API development, and an interactive frontend. It is a course project and prototype, not a full-scale deployment of the complete NCBI taxonomy.

## Features

- **Flexible name search:** match names that contain, start with, or end with a keyword.
- **Paginated results:** Previous/Next navigation with a running total and page counter.
- **Taxon detail pages:** rank, parent taxon, child taxa, and recorded names such as scientific names, common names, and synonyms. The API response also includes the taxon's scientific name.
- **Tree navigation:** click through parents and children to move around the taxonomy.
- **Search context preserved:** "Back to Search Results" returns to the exact search you came from, even after several clicks through the tree.
- **REST API:** the same data is available directly through two documented endpoints (interactive docs at `/docs`).
- **Error handling:** unknown taxon IDs return a 404, and bad inputs are handled in the UI.

## Tech Stack

| Layer | Technology |
|---|---|
| Database | SQLite, SQLModel |
| Backend API | FastAPI, Uvicorn |
| Frontend | Dash, `requests` |
| Language | Python 3.14 |

## Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="images/search_results_human.png" alt="Search results for human" width="100%" />
      <br />
      <strong>Taxonomy Search Results</strong>
    </td>
    <td align="center" width="50%">
      <img src="images/human_taxon_detail.png" alt="Human taxon detail page" width="100%" />
      <br />
      <strong>Human Taxon Details</strong>
    </td>
  </tr>
</table>

## Architecture

The application is organized into three layers: a SQLite database, a FastAPI backend, and a Dash frontend. Each layer has a separate responsibility:

1. **Data loading:** `populate_db.py` reads the NCBI-format `nodes.dmp` and `names.dmp` files and loads taxon and name records into SQLite.
2. **Backend API:** FastAPI uses SQLModel to query the database and exposes endpoints for taxon details and name searches.
3. **Frontend:** The Dash application sends HTTP requests to the API and renders search results, taxon details, and navigation links. It does not access the database directly.

```mermaid
flowchart LR
    D["nodes.dmp / names.dmp"] -->|populate_db.py| DB[("SQLite<br/>taxonomy.db")]
    DB <-->|SQLModel| API["FastAPI<br/>:8080"]
    UI["Dash frontend<br/>:8050"] -->|HTTP requests| API
```

Keeping the frontend separate from the database means the interface interacts with taxonomic data through the API rather than issuing database queries itself.

### Data model

| Table | Column | Description |
|---|---|---|
| `Taxon` | `taxon_id` | Primary key (NCBI taxonomy ID) |
| | `parent_taxon_id` | Foreign key to `Taxon.taxon_id`, or `NULL` for the root |
| | `rank` | Taxonomic rank (species, genus, family, etc.) |
| `TaxonName` | `id` | Primary key |
| | `taxon_id` | Foreign key to `Taxon.taxon_id` |
| | `name` | The name text |
| | `unique_name` | Disambiguated name, when one exists (usually blank) |
| | `name_class` | Type of name (scientific name, genbank common name, synonym, etc.) |

The two tables reflect how the data works. A taxon has many names (taxon 9606 is "Homo sapiens", "human", and "man"), so names live in their own table. Taxonomy is a tree, so `Taxon` points to its own parent through a self-referential foreign key, which handles any depth without extra tables.

### API

**`GET /taxa?tax_id=9606`** returns one taxon with its parent, children, and names. Returns `404` if the taxon does not exist.

```json
{
  "taxon_id": 9606,
  "rank": "species",
  "scientific_name": "Homo sapiens",
  "names": [
    {"name": "Homo sapiens", "name_class": "scientific name"},
    {"name": "human", "name_class": "genbank common name"},
    {"name": "man", "name_class": "common name"}
  ],
  "parent": {"taxon_id": 9605, "scientific_name": "Homo"},
  "children": [
    {"taxon_id": 63221, "rank": "subspecies", "scientific_name": "Homo sapiens neanderthalensis"}
  ]
}
```

**`GET /search?keyword=monkey&mode=contains&page=1&per_page=10`** returns a page of matching names.

| Parameter | Description |
|---|---|
| `keyword` | Text to search for |
| `mode` | `contains` (default), `starts_with`, or `ends_with` |
| `page` | Page number, starting at 1 |
| `per_page` | Results per page, 1 to 100 (default 10) |

```json
{
  "keyword": "monkey",
  "mode": "contains",
  "page": 1,
  "per_page": 10,
  "total": 98,
  "total_pages": 10,
  "results": [
    {"taxon_id": 9534, "name": "African green monkey", "name_class": "genbank common name"}
  ]
}
```

(Results shortened for readability.) An invalid `mode` returns `400`.

## Getting Started

### Prerequisites

- Python 3.14 (earlier 3.10+ versions should also work, but the project was developed on 3.14)

### Installation

```bash
git clone https://github.com/steven150704/Taxonomy-Explorer.git
cd Taxonomy-Explorer

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### Database

A pre-built `taxonomy.db` is included, so you can skip straight to running the app. To generate your own, delete it and run the population script, which reads `data/small_nodes.dmp` and `data/small_names.dmp`:

```bash
rm taxonomy.db                   # Windows: del taxonomy.db
python populate_db.py
```

The script only loads data into an empty database, which is why the old file must be deleted first. To use different input files, edit `nodes_path` and `names_path` near the top of `populate_db.py`. New files must follow the same format as the small files (see `data/database_help.txt`).

### Running the app

The API and the frontend run as two processes. Use two terminals with the virtual environment activated in both, and start the API first.

```bash
# Terminal 1: API (docs at http://localhost:8080/docs)
uvicorn taxon_api:app --port 8080

# Terminal 2: frontend
python dash-app.py
```

Then open http://127.0.0.1:8050.

The frontend expects the API at `http://localhost:8080` (the `API_BASE` setting at the top of `dash-app.py`).

## Usage

1. On the landing page, type a keyword (for example `monkey`), choose a search mode from the drop down, and click **Search**.
2. Go through the results pages with **Previous** and **Next**. The counter shows the total number of matches and the current page.
3. Click a taxon ID (for example `9606`) to open its detail page, then follow the parent link up or a child link down by clicking on them.
4. Click **Back to Search Results** to return to your original search.

## Project Structure

```
.
├── README.md
├── requirements.txt      # Python dependencies
├── database.py           # SQLModel tables (Taxon, TaxonName) and engine setup
├── populate_db.py        # Parses the .dmp files and fills the database
├── taxon_api.py          # FastAPI app (/taxa and /search endpoints)
├── dash-app.py           # Dash frontend (landing, results, and details pages)
├── taxonomy.db           # Pre-built SQLite database
└── data/
    ├── small_nodes.dmp   # Simplified nodes.dmp used to populate Taxon
    ├── small_names.dmp   # Simplified names.dmp used to populate TaxonName
    └── database_help.txt # How the .dmp columns map to the tables
```

## Design Notes

- **Search state lives in the URL.** The keyword, mode, and page are carried in the query string and passed along every parent and child link, so the Back link works no matter how far you navigate. Dash's `dcc.Location` and a single routing callback decide which page to render.
- **The root taxon points to itself** in the NCBI files (taxon 1 is its own parent). The loader stores its parent as `NULL`, which ends upward navigation cleanly instead of looping.
- **Stable pagination.** Results are ordered by name and then ID, so rows do not repeat or shuffle between pages.
- **Safe searching.** Wildcard characters such as `%` and `_` in a keyword are escaped and matched literally.
- **Dynamic layouts.** Pages are rendered by a callback, so the search button does not exist in the initial layout. The app sets `suppress_callback_exceptions=True` for that reason.

## Limitations and Future Work

- **Limited dataset:** The included database contains a small subset of NCBI Taxonomy (659 taxa and 1,251 names). This keeps the course-project demonstration compact, but it does not represent the complete NCBI taxonomy.
- **Search performance:** The total number of matches is calculated by loading all matching rows. A SQL `COUNT` query would be more efficient as the dataset grows.
- **Database query efficiency:** Scientific names for parent and child taxa are retrieved with separate queries. Joins could reduce the number of database queries for larger datasets.
- **Testing:** The project does not currently include automated tests. API tests using FastAPI's `TestClient` would be a useful next addition.

## Data Source

Taxonomy data comes from the [NCBI Taxonomy database](https://www.ncbi.nlm.nih.gov/taxonomy), using the `nodes.dmp` and `names.dmp` dump files.