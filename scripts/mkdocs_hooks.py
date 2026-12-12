"""MkDocs hooks: fill in each page's placeholders, and end each page with a way to raise it.

A guide page writes {{ linear }}/inbox, {{ repo }} and the like, so the workspace it links to
and the place the guide lives are each set once in docs/model.yml. See model.expand.
"""
import pathlib
import posixpath
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import model  # noqa: E402

FOOTER = """

<p class="lwm-raise" markdown>Is something on this page wrong or out of date?
[Raise it]({issue}), or read [how changes are made]({raise_page}).</p>
"""


def on_page_markdown(markdown, page, **kwargs):
    """Fill in the placeholders, then add the footer that raises an issue about this page."""
    src = page.file.src_uri
    query = urllib.parse.urlencode({"template": "1-wrong.yml", "title": f"Guide: {page.title or src}", "page": src})
    raise_page = posixpath.relpath("raise.md", posixpath.dirname(src) or ".")
    footer = "" if src == "raise.md" else FOOTER.format(issue="{{ repo }}/issues/new?" + query, raise_page=raise_page)
    return model.expand(markdown + footer)
