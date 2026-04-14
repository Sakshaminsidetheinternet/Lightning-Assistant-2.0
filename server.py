"""
server.py
The Flask web server for Lightning.
Exposes the AI engine and executor as HTTP API endpoints.
"""

import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv

from core.engine import LightningEngine
from core.executor import SafeExecutor

load_dotenv()

# ── Create the Flask app ───────────────────────────────────────────────────
# __name__ tells Flask where to look for templates and static files
# template_folder → where our HTML files live
# static_folder   → where CSS/JS files live (we won't need this much)

app = Flask(__name__, template_folder="templates")

# CORS lets our browser talk to this server
# Without this, the browser blocks requests for security reasons
CORS(app)

# ── Create one instance of each — shared across all requests ───────────────
engine   = LightningEngine()
executor = SafeExecutor(
    dry_run=os.getenv("DRY_RUN", "false").lower() == "true"
)


# ── Routes ─────────────────────────────────────────────────────────────────
# A route is a URL pattern that Flask listens for.
# When the browser visits that URL, Flask runs the matching function.

@app.route("/")
def index():
    """Serve the main web UI."""
    # render_template looks inside the templates/ folder
    return render_template("index.html")


@app.route("/api/translate", methods=["POST"])
def translate():
    """
    Takes plain English, returns a Linux command as JSON.

    Request:  POST /api/translate
              { "prompt": "show disk usage" }

    Response: { "command": "df -h",
                "explanation": "...",
                "risk": "safe",
                "requires_sudo": false }
    """
    # Get the JSON body from the request
    data   = request.get_json(force=True)
    prompt = (data.get("prompt") or "").strip()

    if not prompt:
        # 400 = Bad Request — the client sent incomplete data
        return jsonify({"error": "prompt is required"}), 400

    try:
        result = engine.translate(prompt)
        return jsonify({
            "command":      result.command,
            "explanation":  result.explanation,
            "risk":         result.risk,
            "requires_sudo": result.requires_sudo,
        })
    except Exception as e:
        # 500 = Internal Server Error — something broke on our side
        return jsonify({"error": str(e)}), 500


@app.route("/api/execute", methods=["POST"])
def execute():
    """
    Runs a shell command and returns the output.

    Request:  POST /api/execute
              { "command": "df -h" }

    Response: { "output": "Filesystem ...",
                "success": true,
                "returncode": 0,
                "blocked": false }
    """
    data    = request.get_json(force=True)
    command = (data.get("command") or "").strip()

    if not command:
        return jsonify({"error": "command is required"}), 400

    result = executor.run(command)

    return jsonify({
        "output":      result.output,
        "stdout":      result.stdout,
        "stderr":      result.stderr,
        "returncode":  result.returncode,
        "success":     result.success,
        "timed_out":   result.timed_out,
        "blocked":     result.blocked,
        "block_reason": result.block_reason,
    })


@app.route("/api/run", methods=["POST"])
def translate_and_run():
    """
    Translates English AND runs it in one step.
    Only auto-executes if the command is safe AND auto_execute is True.

    Request:  POST /api/run
              { "prompt": "show disk usage", "auto_execute": true }
    """
    data         = request.get_json(force=True)
    prompt       = (data.get("prompt") or "").strip()
    auto_execute = data.get("auto_execute", False)

    if not prompt:
        return jsonify({"error": "prompt is required"}), 400

    # Step 1: Translate
    try:
        cmd_result = engine.translate(prompt)
    except Exception as e:
        return jsonify({"error": f"Translation failed: {e}"}), 500

    response = {
        "command":      cmd_result.command,
        "explanation":  cmd_result.explanation,
        "risk":         cmd_result.risk,
        "requires_sudo": cmd_result.requires_sudo,
        "executed":     False,
        "execution":    None,
    }

    # Step 2: Only auto-run if safe and user asked for it
    if auto_execute and cmd_result.risk == "safe":
        exec_result = executor.run(cmd_result.command)
        response["executed"]  = True
        response["execution"] = {
            "output":    exec_result.output,
            "success":   exec_result.success,
            "returncode": exec_result.returncode,
            "blocked":   exec_result.blocked,
        }

    return jsonify(response)


@app.route("/api/clear", methods=["POST"])
def clear():
    """Reset the AI conversation memory."""
    engine.clear_history()
    return jsonify({"status": "cleared"})


@app.route("/api/health")
def health():
    """Quick check that the server is running."""
    return jsonify({
        "status":  "ok",
        "dry_run": executor.dry_run
    })


# ── Start the server ───────────────────────────────────────────────────────

if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "true").lower() == "true"

    print(f"\n⚡ Lightning running at http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=debug)
