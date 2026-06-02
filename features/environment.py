import subprocess
import sys
import time
import os


def before_all(context):
    app_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app', 'app.py'))
    context.server_process = subprocess.Popen([sys.executable, app_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    timeout = 10
    start = time.time()
    while time.time() - start < timeout:
        try:
            import requests
            response = requests.get("http://127.0.0.1:5000/login", timeout=1)
            if response.status_code == 200:
                return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("Flask app did not start in time")


def after_all(context):
    if getattr(context, 'server_process', None):
        context.server_process.terminate()
        context.server_process.wait(timeout=5)
