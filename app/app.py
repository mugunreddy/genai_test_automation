from flask import Flask, jsonify, request, render_template, redirect, url_for, Response
import json

app = Flask(__name__)

VALID_USER = {"username": "admin", "password": "password123"}

@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.json or {}
    username = data.get("username", "")
    password = data.get("password", "")
    if username == VALID_USER["username"] and password == VALID_USER["password"]:
        return jsonify({"success": True, "message": "Login successful"}), 200
    return jsonify({"success": False, "message": "Invalid credentials"}), 401


@app.route('/openapi.json')
def openapi_json():
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Simple Login API",
            "version": "1.0.0",
            "description": "A tiny API for demo and testing"
        },
        "paths": {
            "/api/login": {
                "post": {
                    "summary": "Authenticate user",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "username": {"type": "string"},
                                        "password": {"type": "string"}
                                    },
                                    "required": ["username", "password"]
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Login successful", "content": {"application/json": {}}},
                        "401": {"description": "Invalid credentials", "content": {"application/json": {}}}
                    }
                }
            }
        }
    }
    return Response(json.dumps(spec), mimetype='application/json')


@app.route('/docs')
def swagger_ui():
    # Simple Swagger UI page using CDN-hosted assets
    html = '''<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>API Docs</title>
    <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@4.18.2/swagger-ui.css" />
  </head>
  <body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@4.18.2/swagger-ui-bundle.js"></script>
    <script>
      window.onload = function() {
        const ui = SwaggerUIBundle({
          url: '/openapi.json',
          dom_id: '#swagger-ui',
        });
      };
    </script>
  </body>
</html>'''
    return html

if __name__ == "__main__":
    app.run(port=5000, debug=True)
