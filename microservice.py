"""
Request Management Microservice
CS361 - Group 5
Devs: Octavio & Thomas

A REST API microservice for managing in-game action requests in a
sci-fi space station text adventure game. Players submit requests
(e.g., access a restricted bay, repair systems), and a game
administrator can approve or reject them.
"""

from flask import Flask, request, jsonify
from datetime import datetime, timezone
import uuid

app = Flask(__name__)

# In-memory storage (acts as our "database" for this microservice)
requests_db = {}
request_counter = [1]  # Use list so inner functions can mutate it


def generate_request_id():
    """Generate a unique request ID like REQ-001."""
    req_id = f"REQ-{request_counter[0]:03d}"
    request_counter[0] += 1
    return req_id


def get_timestamp():
    """Return current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ─────────────────────────────────────────────
# POST /api/requests  —  Submit a new request
# ─────────────────────────────────────────────
@app.route("/api/requests", methods=["POST"])
def submit_request():
    data = request.get_json()

    # Validate required fields
    required_fields = ["title", "description", "requester", "category"]
    missing = [f for f in required_fields if f not in data or not data[f]]
    if missing:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing)}"
        }), 400

    req_id = generate_request_id()
    new_request = {
        "request_id": req_id,
        "title": data["title"],
        "description": data["description"],
        "requester": data["requester"],
        "category": data["category"],
        "status": "pending",
        "approval_notes": None,
        "created_at": get_timestamp(),
        "updated_at": None
    }

    requests_db[req_id] = new_request
    return jsonify(new_request), 201


# ─────────────────────────────────────────────
# GET /api/requests  —  Retrieve requests
#   Optional query param: ?status=pending|approved|rejected
# ─────────────────────────────────────────────
@app.route("/api/requests", methods=["GET"])
def get_requests():
    status_filter = request.args.get("status")

    all_requests = list(requests_db.values())

    if status_filter:
        valid_statuses = ["pending", "approved", "rejected"]
        if status_filter not in valid_statuses:
            return jsonify({
                "error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            }), 400
        all_requests = [r for r in all_requests if r["status"] == status_filter]

    # Sort newest first by created_at
    all_requests.sort(key=lambda r: r["created_at"], reverse=True)

    return jsonify({
        "count": len(all_requests),
        "requests": all_requests
    }), 200


# ─────────────────────────────────────────────
# PUT /api/requests/<id>  —  Update request status
# ─────────────────────────────────────────────
@app.route("/api/requests/<request_id>", methods=["PUT"])
def update_request(request_id):
    if request_id not in requests_db:
        return jsonify({"error": f"Request '{request_id}' not found."}), 404

    data = request.get_json()

    if "status" not in data:
        return jsonify({"error": "Missing required field: status"}), 400

    valid_statuses = ["pending", "approved", "rejected"]
    if data["status"] not in valid_statuses:
        return jsonify({
            "error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        }), 400

    # Validate approval_notes length if provided
    notes = data.get("approval_notes", None)
    if notes and len(notes) > 500:
        return jsonify({"error": "approval_notes must be 500 characters or fewer."}), 400

    requests_db[request_id]["status"] = data["status"]
    requests_db[request_id]["approval_notes"] = notes
    requests_db[request_id]["updated_at"] = get_timestamp()

    return jsonify(requests_db[request_id]), 200


# ─────────────────────────────────────────────
# GET /api/requests/<id>  —  Get a single request
# ─────────────────────────────────────────────
@app.route("/api/requests/<request_id>", methods=["GET"])
def get_single_request(request_id):
    if request_id not in requests_db:
        return jsonify({"error": f"Request '{request_id}' not found."}), 404
    return jsonify(requests_db[request_id]), 200


if __name__ == "__main__":
    print("Request Management Microservice running on http://localhost:5000")
    app.run(port=5000, debug=True)

