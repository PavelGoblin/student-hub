#!/usr/bin/env python3
"""
Python IDE Backend Server
Serves the textbook HTML and executes Python code via REST API.
"""
import http.server
import json
import sys
import io
import traceback
import contextlib
import os
import signal
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, TimeoutError

TIMEOUT = 15
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
HTML_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')

executor = ThreadPoolExecutor(max_workers=2)

RESTRICTED_GLOBALS = {
    '__builtins__': {
        'print': print,
        'input': input,
        'len': len,
        'range': range,
        'int': int,
        'float': float,
        'str': str,
        'list': list,
        'dict': dict,
        'tuple': tuple,
        'set': set,
        'bool': bool,
        'type': type,
        'True': True,
        'False': False,
        'None': None,
        'abs': abs,
        'max': max,
        'min': min,
        'sum': sum,
        'round': round,
        'sorted': sorted,
        'reversed': reversed,
        'enumerate': enumerate,
        'zip': zip,
        'map': map,
        'filter': filter,
        'any': any,
        'all': all,
        'isinstance': isinstance,
        'hasattr': hasattr,
        'getattr': getattr,
        'setattr': setattr,
        'open': open,
        'Exception': Exception,
        'ValueError': ValueError,
        'TypeError': TypeError,
        'IndexError': IndexError,
        'KeyError': KeyError,
        'ZeroDivisionError': ZeroDivisionError,
        'StopIteration': StopIteration,
    }
}

def execute_code(code, timeout=TIMEOUT, inputs=None):
    stdout = io.StringIO()
    result = {"output": "", "error": ""}

    # Mock input() if inputs are provided
    if inputs is not None:
        input_iter = iter(inputs)
        def mock_input(prompt=''):
            print(prompt, end='')
            try:
                val = next(input_iter)
                print(val)
                return val
            except StopIteration:
                raise EOFError('No more input values available')
        custom_globals = dict(RESTRICTED_GLOBALS)
        custom_globals['__builtins__']['input'] = mock_input
    else:
        custom_globals = RESTRICTED_GLOBALS

    def run():
        try:
            with contextlib.redirect_stdout(stdout):
                exec(code, custom_globals)
            result["output"] = stdout.getvalue()
        except EOFError:
            result["error"] = "Error: input() এর জন্য মান প্রদান করা হয়নি। ইনপুট প্রয়োজন।"
        except Exception:
            result["error"] = traceback.format_exc()
        return result

    future = executor.submit(run)
    try:
        return future.result(timeout=timeout)
    except TimeoutError:
        return {"output": "", "error": f"Error: Code execution timed out (>{timeout}s)"}
    except Exception as e:
        return {"output": "", "error": f"Error: {str(e)}"}


class IDEHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/run':
            try:
                length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(length)
                data = json.loads(body)
                code = data.get('code', '')
                inputs = data.get('inputs')
                result = execute_code(code, inputs=inputs)
            except Exception as e:
                result = {"output": "", "error": f"Server error: {str(e)}"}
            self.send_response(200)
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode())
        elif parsed.path == '/ping':
            self.send_response(200)
            self._cors()
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ('/', ''):
            self._serve_html()
        else:
            self.send_response(404)
            self.end_headers()

    def _serve_html(self):
        try:
            with open(HTML_FILE, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(500)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(f'Error: {HTML_FILE} not found'.encode())

    def log_message(self, fmt, *args):
        print(f'[IDE] {args[0]} {args[1]} {args[2]}')


def main():
    server = http.server.HTTPServer(('127.0.0.1', PORT), IDEHandler)
    print(f'''
  IDE Server running at http://127.0.0.1:{PORT}
  Open in browser and click "Run Code" to execute Python locally.
  Press Ctrl+C to stop.
''')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down...')
        server.shutdown()


if __name__ == '__main__':
    main()
