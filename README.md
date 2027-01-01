# Simple Web Server

A small, educational HTTP server built in Python.

The project intentionally uses Python's standard library for the HTTP plumbing (`http.server`) while implementing routing, file/directory handling, and HTML rendering ourselves.

## Tutorial Topics Covered

- **Background: how HTTP works**
  - IP, TCP, sockets, ports, and DNS
  - HTTP request/response structure, methods, headers, status codes, and bodies
  - Stateless requests and cookies
  - URL query parameters and URL encoding
  - Using the `requests` library to fetch a page
- **Hello, Web**
  - Serving a fixed HTML page with `BaseHTTPRequestHandler` (adapted to Python 3's `http.server`)
- **Displaying Values**
  - Rendering request information (date/time, client host/port, command, path) into an HTML table
- **Serving Static Pages**
  - Mapping URL paths to files under the current working directory
  - Returning an error page with a `404` status for missing/unreadable files
- **Listing Directories**
  - Serving `index.html` when present in a directory
  - Generating an HTML listing for directories without an `index.html`
  - Strategy/case-handler pattern (`test` / `act`) instead of growing `if` chains
- **The CGI Protocol**
  - Running `.py` files as CGI scripts in a subprocess and returning their stdout
  - The tutorial's example CGI script in `src/time_page.py`
- **Refactoring with `base_case`**
  - Moving shared behavior (`handle_file`, `index_path`) into a parent class
  - Keeping single-use operations (`list_dir`, `run_cgi`) on `RequestHandler`
  - Treating classes as collections of related services and keeping the server extensible

## Project Structure

```text
.
├── src/
│   ├── server.py          # Entrypoint: starts HTTPServer on port 8080
│   ├── request_handler.py # RequestHandler: dispatch, listings, CGI, responses
│   ├── cases.py           # base_case + concrete URL-handling strategies
│   ├── server_exception.py# ServerException for internal server errors
│   └── time_page.py       # Example CGI script (prints current time as HTML)
└── README.md
```

## Getting Started

The server only uses the Python standard library, so no third-party packages are required to run it.

```bash
git clone https://github.com/Dewald-H/Simple-Web-Server-Python.git
cd Simple-Web-Server-Python

# Optional: create/activate a virtual environment (Python 3.10+)
python3 -m venv .venv
source .venv/bin/activate

# Start the server from the repository root
python src/server.py
```

Open <http://localhost:8080> in a browser.

Because paths are resolved with `os.getcwd() + self.path`, run the server from the directory whose files you want to serve.

### Try It Out

| URL | Behavior |
| --- | --- |
| `http://localhost:8080/` | Lists the current directory (or serves `index.html` if present) |
| `http://localhost:8080/src/time_page.py` | Runs the CGI script and returns its HTML output |
| `http://localhost:8080/does-not-exist` | Returns a `404` error page |

Stop the server with `Ctrl+C`.

## Future Improvements

These items come from the tutorial's discussion and footnotes, and are intentionally left out of the current implementation:

- **Stream files instead of reading them fully into memory** — `base_case.handle_file` currently does `reader.read()`, which is unsuitable for very large files (e.g., gigabytes of video). Stream/copy file chunks in a loop and send them to the client.
- **CGI security** — running any `.py` file on the server is intentionally simple here and is **insecure**. Future work should address sandboxing/permissions, resource limits and timeouts, input validation, and avoiding arbitrary code execution from untrusted paths.
- **Configurable error status codes** — `handle_error` always returns `404`, but different failures may need other status codes (e.g., `400`, `403`, `500`). Allow cases to supply the appropriate status.
- **Full CGI protocol support** — pass URL query parameters to CGI programs and handle CGI response headers/environment variables properly instead of only echoing stdout.
- **Pluggable/configured case handlers** — instead of editing the `Cases` list in `RequestHandler`, load handler classes from a configuration file.
- **Safer HTML output** — escape dynamic values (directory entries, request values, error messages) before inserting them into HTML.
- **HTTP methods beyond GET** — add `do_POST` and other handlers where appropriate.