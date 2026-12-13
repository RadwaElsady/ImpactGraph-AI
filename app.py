
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json
import hashlib
from custom_project import create_project
import tempfile
from pathlib import Path
from reason import actual_owl, report, BASE

print('Starting HermiT. Java and Owlready2 are required.', flush=True)
state = actual_owl()


def fresh():
    global state
    digest = hashlib.sha256(
        (BASE / 'ImpactGraph.owl').read_bytes()
    ).hexdigest()

    if digest != state['sha256']:
        state = actual_owl()

    return state


custom_state = None


class Handler(BaseHTTPRequestHandler):

    def reply(self, data, status=200, typ='application/json'):

        if not isinstance(data, bytes):
            data = json.dumps(data).encode()

        self.send_response(status)
        self.send_header('Content-Type', typ)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):

        global custom_state

        if self.path != '/api/upload':
            return self.reply({'error': 'Not found'}, 404)

        try:

            size = int(
                self.headers.get('Content-Length', '0')
            )

            if not 0 < size <= 256000:
                raise ValueError(
                    'CSV must be between 1 and 256000 bytes.'
                )

            text = self.rfile.read(size).decode('utf-8-sig')

            with tempfile.TemporaryDirectory() as folder:

                path = Path(folder) / 'CustomProject.owl'

                create_project(text, path)

                result = actual_owl(path)

                owl_bytes = path.read_bytes()

            custom_state = result

            (BASE / 'CustomProject.owl').write_bytes(owl_bytes)

            return self.reply({
                'components': result['components']
            })

        except ValueError as exc:

            return self.reply({'error': str(exc)}, 400)

        except Exception as exc:

            print(str(exc), flush=True)

            return self.reply({
                'error': 'Custom project analysis failed. See terminal.'
            }, 500)

    def do_GET(self):

        u = urlparse(self.path)

        try:

            if u.path == '/custom_example.csv':

                return self.reply(
                    (BASE / 'custom_example.csv').read_bytes(),
                    typ='text/csv; charset=utf-8'
                )

            if u.path == '/':

                return self.reply(
                    (BASE / 'index.html').read_bytes(),
                    typ='text/html; charset=utf-8'
                )

            if u.path not in (
                '/api/components',
                '/api/impact'
            ):

                return self.reply({'error': 'Not found'}, 404)

            custom = (
                parse_qs(u.query)
                .get('project', ['demo'])[0] == 'custom'
            )

            if custom and custom_state is None:

                return self.reply({
                    'error': 'Upload a CSV first.'
                }, 400)

            if u.path == '/api/components' and not custom:

                s = fresh()

            else:

                s = custom_state if custom else fresh()

            if u.path == '/api/components':

                return self.reply(s['components'])

            target = (
                parse_qs(u.query)
                .get('component', [''])[0]
            )

            if target not in s['components']:

                return self.reply({
                    'error': 'Unknown component'
                }, 400)

            result = report(
                target,
                s['direct'],
                s['closure'],
                s['trace']
            )

            result['sha256'] = s['sha256']
            result['reasoner'] = 'HermiT'

            return self.reply(result)

        except Exception as exc:

            print(str(exc), flush=True)

            return self.reply({
                'error': 'Reasoning failed. See the server terminal; no simulated result is available.'
            }, 500)


print(
    'Open http://127.0.0.1:8000. '
    'Save OWL changes and click Re-analyze.',
    flush=True
)

HTTPServer(
    ('127.0.0.1', 8000),
    Handler
).serve_forever()
