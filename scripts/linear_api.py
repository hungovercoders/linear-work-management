#!/usr/bin/env python3
"""The one client every script here uses to call Linear's GraphQL API.

It turns every failure into a LinearError with a plain message, reads every page of a list,
and waits and tries again when that is safe. A rate limit means Linear did nothing, so any
call can be repeated. After a lost connection or a server error a write may already have
happened, so only a read is repeated.

Requires LINEAR_API_KEY in the environment.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

URL = "https://api.linear.app/graphql"
WAITS = (2, 10, 30)          # seconds before the second, third and fourth tries
RATE_LIMITED, UNREACHABLE = "ratelimited", "unreachable"
# Kinds of failure that a second try could fix. Nothing was refused, so nothing is "by hand".
TRY_AGAIN = (RATE_LIMITED, UNREACHABLE)


class LinearError(Exception):
    """Linear refused or couldn't be reached. `kind` is Linear's own name for the error."""

    def __init__(self, message: str, kind: str = ""):
        super().__init__(message)
        self.kind = kind.lower()


def is_write(q: str) -> bool:
    return q.lstrip().startswith("mutation")


class Client:
    """The tests replace `send`, or the calls built on it, with an in-memory workspace."""

    waits = WAITS

    def send(self, q: str, variables: dict | None = None) -> dict:
        """One request, once."""
        key = os.environ.get("LINEAR_API_KEY", "")
        if not key:
            raise LinearError("LINEAR_API_KEY is not set. Create a personal API key in Linear "
                              "(Settings → Account → Security & access) and export it.")
        req = urllib.request.Request(
            URL, data=json.dumps({"query": q, "variables": variables or {}}).encode(),
            headers={"Authorization": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.load(resp)
        except urllib.error.HTTPError as err:
            kind = RATE_LIMITED if err.code == 429 else UNREACHABLE if err.code >= 500 else ""
            try:
                payload = json.load(err)
            except ValueError:
                payload = None
            if not (isinstance(payload, dict) and payload.get("errors")):
                raise LinearError(f"Linear answered {err.code}", kind) from err
        except (urllib.error.URLError, OSError) as err:
            raise LinearError(f"couldn't reach Linear ({getattr(err, 'reason', err)})", UNREACHABLE) from err
        except ValueError as err:
            raise LinearError("Linear's answer wasn't JSON") from err
        if not isinstance(payload, dict):
            raise LinearError("Linear's answer wasn't a JSON object")
        if payload.get("errors"):
            first = payload["errors"][0]
            ext = first.get("extensions") or {}
            raise LinearError(first.get("message", "unknown error"), f"{ext.get('type', '')} {ext.get('code', '')}")
        if not isinstance(payload.get("data"), dict):
            raise LinearError("Linear's answer had no data in it")
        return payload["data"]

    def gql(self, q: str, variables: dict | None = None) -> dict:
        """A request, repeated after a wait where repeating it can do no harm."""
        for wait in (*self.waits, None):
            try:
                return self.send(q, variables)
            except LinearError as err:
                safe = RATE_LIMITED in err.kind or (UNREACHABLE in err.kind and not is_write(q))
                if wait is None or not safe:
                    raise
                time.sleep(wait)
        raise AssertionError("unreachable")

    def pages(self, q: str, root: str, variables: dict | None = None) -> list[dict]:
        """Every node of a list. The query takes $after and asks for pageInfo."""
        nodes, cursor = [], None
        while True:
            data = self.gql(q, {**(variables or {}), "after": cursor})
            for part in root.split("."):               # "initiative.projects" is a list inside one thing
                data = data[part]
            nodes += data["nodes"]
            if not data["pageInfo"]["hasNextPage"]:
                return nodes
            cursor = data["pageInfo"]["endCursor"]
