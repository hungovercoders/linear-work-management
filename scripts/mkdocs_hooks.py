"""MkDocs hook: fill in each page's Linear placeholders from docs/model.yml.

A guide page writes {{ linear }}/inbox and the like, so the workspace it links to is set
once, under `linear` in the model file. See model.expand.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import model  # noqa: E402


def on_page_markdown(markdown, **kwargs):
    return model.expand(markdown)
