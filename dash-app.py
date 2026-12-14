import dash
from dash import dcc, html, Input, Output, State, dash_table
import requests
import urllib.parse

# Base URL of your FastAPI backend
API_BASE = "http://localhost:8080"

# Initialize the Dash application
app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server  # for deployment if needed

# Set initial layout
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

# ------------------------------------------------------------------------------------

# styling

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

# ------------------------------------------------------------------------------------

# page render functions

# homelink to return to the landing page
def render_home_link():
    return html.Div(
        dcc.Link("Home", href="/", style=link_style),
        style={"marginBottom": "20px"}
    )

# landing page for the application
def render_landing_page():

    # layout for the landing page
    return html.Div([
        # home link to return to the landing page
        render_home_link(),
        # header for the landing page
        html.H1("NCBI Taxonomy Search", style=header_style),
        # Set a default empty string
        dcc.Input(
            id='search-keyword',
            type='text',
            placeholder='Enter search keyword',
            style=input_style,
            value=""
        ),
        # dropdown for selecting the search mode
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

        # search button to trigger the search
        html.Button('Search', id='search-button', n_clicks=0, style=button_style),

        # message area for displaying landing page messages
        html.Div(id='landing-message')
    ], style=container_style)

# render the search results page for the application
def render_search_results_page(keyword, mode, page):
    # fetch the search results from the API based on the keyword, mode, and page
    params = {'keyword': keyword, 'mode': mode, 'page': page, 'per_page': 10}
    try:
        # make the API request to fetch search results
        response = requests.get(f"{API_BASE}/search", params=params)
        # check the response status code to ensure the request was successful
        if response.status_code != 200:
            return html.Div(f"Error fetching search results: {response.status_code}: {response.text}")

        # assign the JSON response to the data variable for further processing
        data = response.json()
    # catch any exceptions that occur during the API request and display an error message
    except Exception as e:
        return html.Div(f"Error fetching search results: {e}")

    # extract the results, total count, and pagination information from the response data (parse the JSON)
    results = data.get('results', [])
    total_count = data.get('total', 0)
    prev_page = page > 1
    next_page = page < data.get('total_pages', 0)

    # table rows for displaying the search results
    table_rows = []
    # iterate over each item in the results and create a table row for it
    for item in results:
        # each row contains the taxonomy ID, name, and class of the item
        tax_id = item.get('taxon_id')
        name_txt = item.get('name')
        name_class = item.get('name_class')
        # create a link to the detail page for the item, passing along the search parameters so the detail page can link back
        link = dcc.Link(
            str(tax_id),
            href=f"/taxon?tax_id={tax_id}&keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page}",
            style=link_style
        )
        # append the table row to the list of table rows
        table_rows.append(html.Tr([
            html.Td(link, style={'border': '1px solid #ccc', 'padding': '8px'}),
            html.Td(name_txt, style={'border': '1px solid #ccc', 'padding': '8px'}),
            html.Td(name_class, style={'border': '1px solid #ccc', 'padding': '8px'})
        ]))

    # create the HTML table for displaying the search results
    table = html.Table(
        [
            html.Thead(
                # header rows for the table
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

    # controls for navigation between pages of search results
    pagination_controls = []
    # add a "Previous" link if there is a previous page
    if prev_page:
        prev_link = dcc.Link(
            "Previous",
            href=f"/search?keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page-1}",
            style=link_style
        )
        pagination_controls.append(prev_link)
    # add a "Next" link if there is a next page
    if next_page:
        next_link = dcc.Link(
            "Next",
            href=f"/search?keyword={urllib.parse.quote(keyword)}&mode={mode}&page={page+1}",
            style=link_style
        )
        pagination_controls.append(next_link)

    # display the total number of results and the current page number in counter_info
    counter_info = html.Div(
        f"Total results: {total_count} | Page: {page}",
        style={"textAlign": "center", "marginTop": "20px", "color": "#555"}
    )

    # return the complete HTML layout for the search results page
    return html.Div([
        render_home_link(),
        html.H1(f"Search Results for '{keyword}' ({mode})", style=header_style),
        table,
        html.Div(pagination_controls, style={'display': 'flex', 'justifyContent': 'space-between', "marginBottom": "20px"}),
        counter_info
    ], style=container_style)


# render the detail page for a specific taxon, including its parent and children
def render_taxon_detail_page(tax_id, search_params=None):
    try:
        # fetch the taxon details from the API using the provided tax_id
        response = requests.get(f"{API_BASE}/taxa", params={'tax_id': tax_id})
        # check the response status code to ensure the request was successful
        if response.status_code != 200:
            return html.Div(f"Error fetching taxon details: {response.status_code}: {response.text}")
        # assign the JSON response to the data variable
        data = response.json()
    # catch any exceptions that occur during the API request and display an error message
    except Exception as e:
        return html.Div(f"Error fetching taxon details: {e}")

    # keep the search parameters on parent/child links so "Back to Search Results" still works
    context = ""

    # create string to append to parent/child links for maintaining search context
    if search_params and "keyword" in search_params and "mode" in search_params and "page" in search_params:
        context = f"&keyword={urllib.parse.quote(search_params['keyword'])}&mode={search_params['mode']}&page={search_params['page']}"

    # list of HTML elements to be rendered on the detail page
    details = [
        render_home_link(),
        html.H1(f"Taxon Details: {data.get('taxon_id')}", style=header_style),
        html.P(f"Rank: {data.get('rank')}", style={"fontSize": "18px", "color": "#333"}),
    ]

    # for parents
    # fetch parent details from the data dictionary
    parent = data.get('parent')
    # if a parent exists, create a link to the parent's detail page
    if parent:
        # extract the parent's taxon ID and scientific name
        parent_id = parent.get('taxon_id')
        parent_name = parent.get('scientific_name') or f"Taxon {parent_id}"

        # create a link to the parent's detail page with the search context appended
        parent_link = dcc.Link(
            f"{parent_name} ({parent_id})",
            href=f"/taxon?tax_id={parent_id}{context}",
            style=link_style
        )
        # append the parent link to the details list
        details.append(html.P(["Parent: ", parent_link], style={"fontSize": "18px", "color": "#333"}))
    # if no parent exists, display a message indicating so
    else:
        details.append(html.P("No Parent", style={"fontSize": "18px", "color": "#333"}))

    # for children
    # fetch children details from the data dictionary
    children = data.get('children', [])
    # if children exist, create a table to display them (same as parent)
    if children:
        # create a list to store the child rows for the table (can have multiple children, but only one parent)
        child_rows = []
        # for each child
        for child in children:
            # extract the child's taxon ID and scientific name
            child_id = child.get('taxon_id')
            child_scientific = child.get('scientific_name') or f"Taxon {child_id}"

            # create a link to the child's detail page with the search context appended
            child_link = dcc.Link(
                f"{child_scientific} ({child_id})",
                href=f"/taxon?tax_id={child_id}{context}",
                style=link_style
            )
            # append the child link and rank to the child row for the table
            child_rows.append(html.Tr([
                html.Td(child_link, style={'border': '1px solid #ccc', 'padding': '8px'}),
                html.Td(child.get('rank', 'N/A'), style={'border': '1px solid #ccc', 'padding': '8px'})
            ]))
        # create the children table with the collected child rows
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
        # append the children table to the details list
        details.append(html.H2("Children", style={"color": "#333", "textAlign": "center", "marginTop": "20px"}))
        details.append(children_table)
    # if no children exist, display a message indicating so
    else:
        details.append(html.P("No children available.", style={"textAlign": "center", "color": "#555"}))

    # for names
    # extract the list of names from the data dictionary
    names = data.get('names', [])
    # if names exist, create a table to display them
    if names:
        name_rows = []
        # for each name, create a row for the table
        for name in names:
            # append the name and class to the row
            name_rows.append(html.Tr([
                html.Td(name.get('name'), style={'border': '1px solid #ccc', 'padding': '8px'}),
                html.Td(name.get('name_class'), style={'border': '1px solid #ccc', 'padding': '8px'})
            ]))
        
        # create the names table with the collected name rows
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
        # append the names table to the details list
        details.append(html.H2("Names", style={"color": "#333", "textAlign": "center", "marginTop": "20px"}))
        details.append(names_table)
    # if no names exist, display a message indicating so
    else:
        details.append(html.P("No names available.", style={"textAlign": "center", "color": "#555"}))

    # navigate back to the previous search results after viewing a taxon detail page
    if search_params and "keyword" in search_params and "mode" in search_params and "page" in search_params:
        back_link = dcc.Link(
            "Back to Search Results",
            href=f"/search?keyword={urllib.parse.quote(search_params['keyword'])}&mode={search_params['mode']}&page={search_params['page']}",
            style={**link_style, "marginTop": "20px", "display": "block", "textAlign": "center"}
        )
        details.append(back_link)

    return html.Div(details, style=container_style)

# ------------------------------------------------------------------------------------

# callbacks

# whenever the URL's path or its query string changes, put the return value into the children of the component with id 'page-content'
@app.callback(
    Output('page-content', 'children'),
    [Input('url', 'pathname'),
     Input('url', 'search')]
)
def display_page(pathname, search):
    query = {}

    # parse the query string into a dictionary
    if search:
        # remove the leading '?' from the search string before parsing it into a dictionary
        search = search.lstrip('?')
        query = dict(urllib.parse.parse_qsl(search))

    # determine which page to render based on the pathname and query parameters
    if pathname in ["/", "/landing"]:
        return render_landing_page()

    # render the search results page if the pathname is '/search'
    elif pathname == "/search":
        # extract the keyword, mode, and page parameters from the query dictionary
        keyword = query.get('keyword', '')
        mode = query.get('mode', 'contains')
        try:
            # convert the page parameter to an integer, defaulting to 1 if invalid
            page = int(query.get('page', '1'))
        except ValueError:
            page = 1
        # render the search results page with the extracted parameters
        return render_search_results_page(keyword, mode, page)
    # render the taxon detail page if the pathname is '/taxon'
    elif pathname == "/taxon":
        # extract the tax_id parameter from the query dictionary
        tax_id = query.get('tax_id')
        if tax_id is None:
            return html.Div("No tax_id provided.", style=container_style)
        # try to convert the tax_id to an integer
        try:
            tax_id = int(tax_id)
        except ValueError:
            return html.Div("Invalid tax_id.", style=container_style)
        # render the taxon detail page with the converted tax_id and the original query parameters
        return render_taxon_detail_page(tax_id, search_params=query)
    else:
        return html.Div("404 Page Not Found", style=container_style)

# redirect the user to the search results page when the search button is clicked
@app.callback(
    [Output('url', 'pathname'), Output('url', 'search')],
    [Input('search-button', 'n_clicks')],
    [State('search-keyword', 'value'),
     State('search-mode', 'value')],
    prevent_initial_call=True
)
def redirect_search(n_clicks, keyword, mode):
    # only redirect if the search button has been clicked and a keyword is provided, otherwise do nothing
    if n_clicks and keyword:
        # construct the new URL path and query string for the search results page
        new_path = "/search"
        new_search = f"?keyword={urllib.parse.quote(keyword)}&mode={mode}&page=1"
        # return the new path and query string to update the URL
        return new_path, new_search
    return dash.no_update, dash.no_update


# ------------------------------------------------------------------------------------

# run dash app
if __name__ == '__main__':
    app.run(debug=True)