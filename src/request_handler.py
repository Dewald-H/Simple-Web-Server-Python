import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler

from cases import (
    case_always_fail,
    case_cgi_file,
    case_directory_index_file,
    case_directory_no_index_file,
    case_existing_file,
    case_no_file,
)


class RequestHandler(BaseHTTPRequestHandler):
    '''
    If the requested path maps to a file, that file is served.
    If anything goes wrong, an error page is constructed.
    '''

    Cases = [
        case_no_file(),
        case_cgi_file(),
        case_existing_file(),
        case_directory_index_file(),
        case_directory_no_index_file(),
        case_always_fail(),
    ]

    # Error template
    Error_Page = '''\
    <html>
      <body>
        <h1>Error accessing {path}</h1>
        <p>{msg}</p>
      </body>
    </html>
    '''

    # Directory listing template
    Listing_Page = '''\
    <html>
      <body>
        <ul>
        {0}
        </ul>
      </body>
    </html>
    '''

    # Handle a GET request
    def do_GET(self):
        try:
            # Figure out what exactly is being requested
            self.full_path = os.getcwd() + self.path

            # Figure out how to handle it
            for case in self.Cases:
                if case.test(self):
                    case.act(self)
                    break

        # Handle errors
        except Exception as msg:
            self.handle_error(msg)

    # Serve a listing of a directory's contents
    def list_dir(self, full_path):
        try:
            entries = os.listdir(full_path)
            bullets = [
                '<li>{0}</li>'.format(entry)
                for entry in entries
                if not entry.startswith('.')
            ]
            page = self.Listing_Page.format('\n'.join(bullets))
            self.send_content(page)
        except OSError as msg:
            msg = "'{0}' cannot be listed: {1}".format(self.path, msg)
            self.handle_error(msg)

    # Run a CGI program and send its output to the client
    def run_cgi(self, full_path):
        cmd = [sys.executable, full_path]
        result = subprocess.run(cmd, capture_output=True, check=True)
        self.send_content(result.stdout)

    # Handle unknown objects
    def handle_error(self, msg):
        content = self.Error_Page.format(path=self.path, msg=msg)
        self.send_content(content, 404)

    # Send content to client
    def send_content(self, content, status=200):
        if isinstance(content, str):
            content = content.encode('utf-8')

        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)
