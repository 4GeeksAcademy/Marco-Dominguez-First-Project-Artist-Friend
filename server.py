try:
    # try to import flask, or return error if has not been installed
    from flask import Flask
    from flask import send_from_directory
except ImportError:
    print("You don't have Flask installed, run `$ pip3 install flask` and try again")
    exit(1)

import os
import subprocess
from datetime import timedelta

static_file_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), './')
app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = timedelta(hours=24)

HAS_APP_PY = os.path.exists("app.py")
HAS_INDEX_HTML = os.path.exists("index.html")

# Serving the index file
@app.route('/', methods=['GET'])
def serve_dir_directory_index():
    if HAS_APP_PY:
        # if app.py exists we use the render function
        out = subprocess.Popen(['python3','app.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        stdout,stderr = out.communicate()
        return stdout if out.returncode == 0 else f"<pre style='color: red;'>{stdout.decode('utf-8')}</pre>"
    if HAS_INDEX_HTML:
        response = send_from_directory(static_file_dir, 'index.html')
        response.cache_control.max_age = 0
        response.cache_control.no_cache = True
        return response
    else:
        return "<h1 align='center'>404</h1><h2 align='center'>Missing index.html file</h2><p align='center'><img src='https://github.com/4GeeksAcademy/html-hello/blob/main/.vscode/rigo-baby.jpeg?raw=true' /></p>"

# Serving any other image
@app.route('/<path:path>', methods=['GET'])
def serve_any_other_file(path):
    if not os.path.isfile(os.path.join(static_file_dir, path)):
        path = os.path.join(path, 'index.html')
    response = send_from_directory(static_file_dir, path)

    # Cache static assets aggressively while keeping HTML fresh.
    if path.endswith('.html'):
        response.cache_control.max_age = 0
        response.cache_control.no_cache = True
    else:
        response.cache_control.public = True
        response.cache_control.max_age = 86400
    return response

app.run(host='0.0.0.0', port=3000, debug=False, threaded=True)
