import dash
from dash import dcc, html, Input, Output, State, dash_table
import requests
import urllib.parse

# Base URL of your FastAPI backend
API_BASE = "http://localhost:8080"

app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server  # for deployment if needed

# Set initial layout
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

# ------------------------
# Styling Constants
# ------------------------
container_style = {
    "maxWidth": "900px",
    "margin": "auto",
    "padding": "20px",
    "backgroundColor": "#f9f9f9",
    "borderRadius": "10px",
    "fontFamily": "Arial, sans-serif",
    "boxShadow": "0px 0px 10px rgba(0,0,0,0.1)",
}
header_style = {"color": "#333", "textAlign": "center", "marginBottom": "20px"}
link_style = {"textDecoration": "none", "color": "#007BFF", "fontWeight": "bold"}
button_style = {
    "padding": "10px 20px",
    "fontSize": "16px",
    "marginTop": "10px",
    "backgroundColor": "#007BFF",
    "color": "#fff",
    "border": "none",
    "borderRadius": "5px",
    "cursor": "pointer",
}
input_style = {"width": "100%", "padding": "10px", "fontSize": "16px", "marginBottom": "10px"}
# ------------------------

# page render functions

def render_home_link():
    return html.Div(
        dcc.Link("Home", href="/", style=link_style),
        style={"marginBottom": "20px"}
    )


def render_landing_page():
    return html.Div([
        render_home_link(),
        html.H1("NCBI Taxonomy Search", style=header_style),
        # Set a default empty string so the input is controlled
        dcc.Input(
            id='search-keyword',
            type='text',
            placeholder='Enter search keyword',
            style=input_style,
            value=""
        ),
        dcc.Dropdown(
            id='search-mode',
            options=[
                {'label': 'Contains', 'value': 'contains'},
                {'label': 'Starts With', 'value': 'starts_with'},
                {'label': 'Ends With', 'value': 'ends_with'}
            ],
            value='contains',
            clearable=False,
            style={"marginBottom": "10px"}
        ),
        html.Button('Search', id='search-button', n_clicks=0, style=button_style),
        html.Div(id='landing-message')
    ], style=container_style)


def render_search_results_page(keyword, mode, page):
    params = {'keyword': keyword, 'mode': mode, 'page': page, 'per_page': 10}
    try:
        response = requests.get(f"{API_BASE}/search", params=params)
        if response.status_code != 200:
            return html.Div(f"Error fetching search results: {response.status_code}: {response.text}")
        data = response.json()
    except Exception as e:
        return html.Div(f"Error fetching search results: {e}")

    results = data.get('results', [])
    total_count = data.get('total', 0)
    prev_page = page > 1
    next_page = page < data.get('total_pages', 0)

    table_rows = []
    for item in results:
        tax_id = item.get('taxon_id')
        name_txt = item.get('name')
        name_class = item.get('name_class')
        # Pass along the search parameters so the detail page can link back
        link = dcc.Link(
            str(tax_id),
            href=f"/taxon?tax_id={tax_id}&keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page}",
            style=link_style
        )
        table_rows.append(html.Tr([
            html.Td(link, style={'border': '1px solid #ccc', 'padding': '8px'}),
            html.Td(name_txt, style={'border': '1px solid #ccc', 'padding': '8px'}),
            html.Td(name_class, style={'border': '1px solid #ccc', 'padding': '8px'})
        ]))

    table = html.Table(
        [
            html.Thead(
                html.Tr([
                    html.Th("Taxonomy ID", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"}),
                    html.Th("Name", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"}),
                    html.Th("Class", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"})
                ])
            ),
            html.Tbody(table_rows)
        ],
        style={'width': '100%', 'borderCollapse': 'collapse', 'marginBottom': '20px'}
    )

    pagination_controls = []
    if prev_page:
        prev_link = dcc.Link(
            "Previous",
            href=f"/search?keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page-1}",
            style=link_style
        )
        pagination_controls.append(prev_link)
    if next_page:
        next_link = dcc.Link(
            "Next",
            href=f"/search?keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page+1}",
            style=link_style
        )
        pagination_controls.append(next_link)

    counter_info = html.Div(
        f"Total results: {total_count} | Page: {page}",
        style={"textAlign": "center", "marginTop": "20px", "color": "#555"}
    )

    return html.Div([
        render_home_link(),
        html.H1(f"Search Results for '{keyword}' ({mode})", style=header_style),
        table,
        html.Div(pagination_controls, style={'display': 'flex', 'justifyContent': 'space-between', "marginBottom": "20px"}),
        counter_info
    ], style=container_style)



def render_taxon_detail_page(tax_id, search_params=None):
    try:
        response = requests.get(f"{API_BASE}/taxa", params={'tax_id': tax_id})
        if response.status_code != 200:
            return html.Div(f"Error fetching taxon details: {response.status_code}: {response.text}")
        data = response.json()
    except Exception as e:
        return html.Div(f"Error fetching taxon details: {e}")

    # Keep the search parameters on parent/child links so "Back to Search Results" still works
    context = ""
    if search_params and "keyword" in search_params and "mode" in search_params and "page" in search_params:
        context = f"&keyword={urllib.parse.quote(search_params['keyword'])}&mode={search_params['mode']}&page={search_params['page']}"

    details = [
        render_home_link(),
        html.H1(f"Taxon Details: {data.get('taxon_id')}", style=header_style),
        html.P(f"Rank: {data.get('rank')}", style={"fontSize": "18px", "color": "#333"}),
    ]

    # --- Parent Section ---
    parent = data.get('parent')
    if parent:
        parent_id = parent.get('taxon_id')
        parent_name = parent.get('scientific_name') or f"Taxon {parent_id}"

        parent_link = dcc.Link(
            f"{parent_name} ({parent_id})",
            href=f"/taxon?tax_id={parent_id}{context}",
            style=link_style
        )
        details.append(html.P(["Parent: ", parent_link], style={"fontSize": "18px", "color": "#333"}))
    else:
        details.append(html.P("No Parent", style={"fontSize": "18px", "color": "#333"}))

    # --- Children Section ---
    children = data.get('children', [])
    if children:
        child_rows = []
        for child in children:
            child_id = child.get('taxon_id')
            child_scientific = child.get('scientific_name') or f"Taxon {child_id}"

            child_link = dcc.Link(
                f"{child_scientific} ({child_id})",
                href=f"/taxon?tax_id={child_id}{context}",
                style=link_style
            )
            child_rows.append(html.Tr([
                html.Td(child_link, style={'border': '1px solid #ccc', 'padding': '8px'}),
                html.Td(child.get('rank', 'N/A'), style={'border': '1px solid #ccc', 'padding': '8px'})
            ]))

        children_table = html.Table(
            [
                html.Thead(
                    html.Tr([
                        html.Th("Child Taxon", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"}),
                        html.Th("Rank", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"})
                    ])
                ),
                html.Tbody(child_rows)
            ],
            style={'width': '100%', 'borderCollapse': 'collapse', 'marginTop': '20px'}
        )
        details.append(html.H2("Children", style={"color": "#333", "textAlign": "center", "marginTop": "20px"}))
        details.append(children_table)
    else:
        details.append(html.P("No children available.", style={"textAlign": "center", "color": "#555"}))

    # --- Names Section ---
    names = data.get('names', [])
    if names:
        name_rows = []
        for name in names:
            name_rows.append(html.Tr([
                html.Td(name.get('name'), style={'border': '1px solid #ccc', 'padding': '8px'}),
                html.Td(name.get('name_class'), style={'border': '1px solid #ccc', 'padding': '8px'})
            ]))

        names_table = html.Table(
            [
                html.Thead(
                    html.Tr([
                        html.Th("Name", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"}),
                        html.Th("Class", style={'border': '1px solid #ccc', 'padding': '8px', "backgroundColor": "#f0f0f0"})
                    ])
                ),
                html.Tbody(name_rows)
            ],
            style={'width': '100%', 'borderCollapse': 'collapse', 'marginTop': '20px'}
        )
        details.append(html.H2("Names", style={"color": "#333", "textAlign": "center", "marginTop": "20px"}))
        details.append(names_table)
    else:
        details.append(html.P("No names available.", style={"textAlign": "center", "color": "#555"}))

    # --- Back to Search Results Link ---
    if search_params and "keyword" in search_params and "mode" in search_params and "page" in search_params:
        back_link = dcc.Link(
            "Back to Search Results",
            href=f"/search?keyword={urllib.parse.quote(search_params['keyword'])}&mode={search_params['mode']}&page={search_params['page']}",
            style={**link_style, "marginTop": "20px", "display": "block", "textAlign": "center"}
        )
        details.append(back_link)

    return html.Div(details, style=container_style)

# ------------------------

# callbacks
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname'),
     Input('url', 'search')]
)
def display_page(pathname, search):
    query = {}
    if search:
        search = search.lstrip('?')
        query = dict(urllib.parse.parse_qsl(search))

    if pathname in ["/", "/landing"]:
        return render_landing_page()
    elif pathname == "/search":
        keyword = query.get('keyword', '')
        mode = query.get('mode', 'contains')
        try:
            page = int(query.get('page', '1'))
        except ValueError:
            page = 1
        return render_search_results_page(keyword, mode, page)
    elif pathname == "/taxon":
        tax_id = query.get('tax_id')
        if tax_id is None:
            return html.Div("No tax_id provided.", style=container_style)
        try:
            tax_id = int(tax_id)
        except ValueError:
            return html.Div("Invalid tax_id.", style=container_style)
        return render_taxon_detail_page(tax_id, search_params=query)
    else:
        return html.Div("404 Page Not Found", style=container_style)


@app.callback(
    [Output('url', 'pathname'), Output('url', 'search')],
    [Input('search-button', 'n_clicks')],
    [State('search-keyword', 'value'),
     State('search-mode', 'value')],
    prevent_initial_call=True
)
def redirect_search(n_clicks, keyword, mode):
    if n_clicks and keyword:
        new_path = "/search"
        new_search = f"?keyword={urllib.parse.quote(keyword)}&mode={mode}&page=1"
        return new_path, new_search
    return dash.no_update, dash.no_update


# ------------------------
# Run the Dash app
# ------------------------
if __name__ == '__main__':
    app.run(debug=True)