import webbrowser
from urllib.parse import urlencode

def search(query):
    if not query.strip():
        return 'What would you like to search for?'
    url = 'https://www.google.com/search?' + urlencode({'q': query})
    if not webbrowser.open(url):
        return 'Unable to open your browser.'
    return f'Opened a Google search for {query}.'
