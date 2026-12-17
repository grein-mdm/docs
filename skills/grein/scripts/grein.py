#!/usr/bin/env python3
"""Call the Grein REST API with the key in GREIN_API_KEY, at the address in GREIN_URL.

Usage:
  grein.py GET  PATH [--all] [--out FILE]
  grein.py POST|PUT|PATCH|DELETE PATH [--data JSON | --data @FILE | --data -]
  grein.py UPLOAD PATH FILE [--source SOURCE]

PATH starts with /api/, for example "/api/v1/company?country=SE&employees.gte=50".
Quote it in the shell: it often contains & and ?.

  --all         GET a list: follow every page and print { "data": [...], "total": n }.
  --out FILE    Save the response to FILE (for an export, which is a Parquet file).
  --data        The JSON body: inline, @file to read a file, or - to read standard input.
  --source      For UPLOAD: the source to load into (or give ?source= in PATH).

The response is printed (JSON pretty-printed) and the HTTP status goes to standard error.
The exit code is 0 for 2xx (including 207: check each row), 1 for an error answer, and
2 for a usage or connection problem. On 429 and 503 the script waits Retry-After seconds
and tries again, up to 5 times. The key is never printed.
"""

import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

MAX_TRIES = 6
MAX_WAIT = 120


def fail(message):
    print(f"grein.py: {message}", file=sys.stderr)
    sys.exit(2)


def settings():
    base = os.environ.get("GREIN_URL", "").rstrip("/")
    key = os.environ.get("GREIN_API_KEY", "")
    if not base:
        fail("GREIN_URL is not set. Ask the user to set it to the Grein address, e.g. https://app.grein.se.")
    if not key:
        fail("GREIN_API_KEY is not set. Ask the user to create an API key in Grein (Settings > API Access) "
             "and put it in that environment variable. Don't ask for the key itself.")
    if not base.startswith(("https://", "http://")):
        fail("GREIN_URL must start with https://.")
    return base, key


def request(method, path, body=None, content_type=None):
    """Send one request, retrying on 429 and 503. Returns (status, headers, bytes)."""
    if not path.startswith("/api/"):
        fail("PATH must start with /api/ (the address comes from GREIN_URL).")
    base, key = settings()
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json, text/markdown, */*",
               "User-Agent": "grein-skill"}
    if content_type:
        headers["Content-Type"] = content_type
    for attempt in range(1, MAX_TRIES + 1):
        req = urllib.request.Request(base + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=300) as res:
                return res.status, res.headers, res.read()
        except urllib.error.HTTPError as err:
            data = err.read()
            if err.code in (429, 503) and attempt < MAX_TRIES:
                wait = retry_after(err.headers, attempt)
                print(f"HTTP {err.code}: waiting {wait} s before trying again ({attempt}/{MAX_TRIES - 1})", file=sys.stderr)
                time.sleep(wait)
                continue
            return err.code, err.headers, data
        except urllib.error.URLError as err:
            fail(f"Could not reach {base}: {err.reason}")
    return None


def retry_after(headers, attempt):
    try:
        return min(MAX_WAIT, max(1, int(headers.get("Retry-After", ""))))
    except ValueError:
        return min(MAX_WAIT, 2 ** attempt)


def show(status, headers, data, out=None):
    print(f"HTTP {status}", file=sys.stderr)
    if out:
        with open(out, "wb") as f:
            f.write(data)
        print(f"Saved {len(data)} bytes to {out}", file=sys.stderr)
    else:
        kind = headers.get("Content-Type", "") if headers else ""
        if "json" in kind:
            try:
                print(json.dumps(json.loads(data), indent=2, ensure_ascii=False))
            except ValueError:
                print(data.decode("utf-8", "replace"))
        elif kind.startswith("text/") or not data:
            print(data.decode("utf-8", "replace"))
        else:
            print(f"(binary response, {len(data)} bytes: use --out FILE to save it)")
    sys.exit(0 if 200 <= status < 300 else 1)


def with_param(path, name, value):
    parts = urllib.parse.urlsplit(path)
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if k != name]
    query.append((name, str(value)))
    return urllib.parse.urlunsplit(("", "", parts.path, urllib.parse.urlencode(query), ""))


def get_all(path):
    """Every page of a list: { data, total }."""
    if "pageSize=" not in path:
        path = with_param(path, "pageSize", 200)
    rows, page, total_pages = [], 1, 1
    while page <= total_pages:
        status, headers, data = request("GET", with_param(path, "page", page))
        if status != 200:
            show(status, headers, data)
        body = json.loads(data)
        rows.extend(body.get("data", []))
        total_pages = body.get("totalPages", 1)
        print(f"page {page}/{total_pages}", file=sys.stderr)
        page += 1
    print(json.dumps({"data": rows, "total": len(rows)}, indent=2, ensure_ascii=False))
    sys.exit(0)


def read_data(value):
    if value is None:
        return None
    if value == "-":
        text = sys.stdin.read()
    elif value.startswith("@"):
        with open(value[1:], encoding="utf-8") as f:
            text = f.read()
    else:
        text = value
    try:
        json.loads(text)
    except ValueError as err:
        fail(f"--data is not valid JSON: {err}")
    return text.encode("utf-8")


def upload(path, file_name, source):
    if source:
        path = with_param(path, "source", source)
    boundary = uuid.uuid4().hex
    with open(file_name, "rb") as f:
        content = f.read()
    kind = mimetypes.guess_type(file_name)[0] or "application/octet-stream"
    name = os.path.basename(file_name).replace('"', "")
    body = b"".join([
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
        f"Content-Type: {kind}\r\n\r\n".encode(),
        content,
        f"\r\n--{boundary}--\r\n".encode(),
    ])
    show(*request("POST", path, body, f"multipart/form-data; boundary={boundary}"))


def main(argv):
    if len(argv) < 2 or argv[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if argv and argv[0] in ("-h", "--help") else 2)
    method, path, rest = argv[0].upper(), argv[1], argv[2:]
    options, positional = {}, []
    i = 0
    while i < len(rest):
        arg = rest[i]
        if arg == "--all":
            options["all"] = True
        elif arg in ("--data", "--out", "--source"):
            if i + 1 >= len(rest):
                fail(f"{arg} needs a value.")
            options[arg[2:]] = rest[i + 1]
            i += 1
        else:
            positional.append(arg)
        i += 1

    if method == "UPLOAD":
        if len(positional) != 1:
            fail("UPLOAD needs the file to upload: grein.py UPLOAD PATH FILE [--source SOURCE].")
        upload(path, positional[0], options.get("source"))
    if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
        fail(f"Unknown method {method}.")
    if positional:
        fail(f"Unexpected argument {positional[0]!r}. Quote the PATH if it contains & or ?.")
    if options.get("all"):
        if method != "GET":
            fail("--all is for GET.")
        get_all(path)
    body = read_data(options.get("data"))
    if body is None and method in ("POST", "PUT", "PATCH"):
        body = b"{}"
    show(*request(method, path, body, "application/json" if body is not None else None), out=options.get("out"))


if __name__ == "__main__":
    main(sys.argv[1:])
