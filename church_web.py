from flask import Flask, render_template, request, redirect, url_for, flash
import requests

app = Flask(__name__)
app.secret_key = "church-secret-key"

BASE_URL = "http://localhost:5000/api/requests"

departments = [
    "Elders Corp",
    "Deacon Department",
    "Deaconess Department",
    "Sabbath School",
    "Missionary Work",
    "Youth Society",
    "Women Department"
]

request_types = [
    "Event Support",
    "Resources",
    "Schedule Coordination",
    "General"
]


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/department", methods=["GET", "POST"])
def department():
    if request.method == "POST":
        dept = request.form.get("department")
        title = request.form.get("title", "").strip()
        category = request.form.get("category")
        description = request.form.get("description", "").strip()

        payload = {
            "title": title,
            "description": description,
            "requester": dept,
            "category": category
        }

        try:
            response = requests.post(BASE_URL, json=payload, timeout=5)
            if response.status_code == 201:
                flash("Request submitted successfully.", "success")
            else:
                error_msg = response.json().get("error", "Unknown error")
                flash(f"Error: {error_msg}", "danger")
        except requests.exceptions.RequestException as e:
            flash(f"Could not connect to microservice: {e}", "danger")

        return redirect(url_for("department"))

    # GET: show all requests for selected department if present
    selected_dept = request.args.get("department")
    dept_requests = []

    if selected_dept:
        try:
            response = requests.get(BASE_URL, params={"requester": selected_dept}, timeout=5)
            if response.status_code == 200:
                dept_requests = response.json().get("requests", [])
        except requests.exceptions.RequestException:
            pass

    return render_template(
        "department.html",
        departments=departments,
        request_types=request_types,
        selected_dept=selected_dept,
        dept_requests=dept_requests
    )


@app.route("/elder")
def elder():
    all_requests = []
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code == 200:
            all_requests = response.json().get("requests", [])
    except requests.exceptions.RequestException as e:
        flash(f"Could not connect to microservice: {e}", "danger")

    return render_template("elder.html", requests_list=all_requests)


@app.route("/review/<request_id>", methods=["GET", "POST"])
def review_request(request_id):
    if request.method == "POST":
        decision = request.form.get("decision")
        notes = request.form.get("approval_notes", "").strip()

        status_map = {
            "approve": "approved",
            "reject": "rejected"
        }

        status = status_map.get(decision)
        if not status:
            flash("Invalid decision.", "danger")
            return redirect(url_for("review_request", request_id=request_id))

        payload = {
            "status": status,
            "approval_notes": notes if notes else None
        }

        try:
            response = requests.put(f"{BASE_URL}/{request_id}", json=payload, timeout=5)
            if response.status_code == 200:
                flash(f"Request {request_id} updated successfully.", "success")
                return redirect(url_for("elder"))
            else:
                error_msg = response.json().get("error", "Unknown error")
                flash(f"Error: {error_msg}", "danger")
        except requests.exceptions.RequestException as e:
            flash(f"Could not connect to microservice: {e}", "danger")

    req_data = None
    try:
        response = requests.get(f"{BASE_URL}/{request_id}", timeout=5)
        if response.status_code == 200:
            req_data = response.json()
        else:
            flash("Request not found.", "danger")
            return redirect(url_for("elder"))
    except requests.exceptions.RequestException as e:
        flash(f"Could not connect to microservice: {e}", "danger")
        return redirect(url_for("elder"))

    return render_template("review.html", req=req_data)


@app.route("/pastor")
def pastor():
    all_requests = []
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code == 200:
            all_requests = response.json().get("requests", [])
    except requests.exceptions.RequestException as e:
        flash(f"Could not connect to microservice: {e}", "danger")

    return render_template("pastor.html", requests_list=all_requests)


if __name__ == "__main__":
    print("Church web app running on http://localhost:8000")
    app.run(port=8000, debug=True)