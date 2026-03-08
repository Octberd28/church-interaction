# Church Interaction Manager – Request Management Microservice

## Overview

The **Church Interaction Manager** is a prototype system designed to help church departments submit and manage internal requests such as event support, resource needs, and scheduling coordination.

This project was developed for **CS361** and demonstrates a **microservice architecture** where a request management microservice communicates with a frontend application through a RESTful HTTP API.

The system allows:

* Department leaders to submit requests
* The First Elder to review and approve or reject requests
* The Pastor to monitor all activity

The backend microservice manages all request data, while the frontend interface allows users to interact with the system.

---

## System Architecture

```
Browser
   ↓
church_web.py (Frontend Flask App)
   ↓ HTTP + JSON
microservice.py (Request Management Microservice)
```

### Components

| Component              | Description                                                   |
| ---------------------- | ------------------------------------------------------------- |
| `microservice.py`      | REST API that stores and manages all request data             |
| `church_web.py`        | Browser-based interface for interacting with the microservice |
| `church_management.py` | Terminal prototype used during early development              |
| `templates/`           | HTML templates used by the web interface                      |

---

## Communication Contract

The frontend communicates with the microservice using a **REST API over HTTP**.

### Base Endpoint

```
http://localhost:5000/api/requests
```

### API Endpoints

#### Submit a Request

```
POST /api/requests
```

Example request body:

```json
{
  "title": "Projector Needed",
  "description": "Projector required for youth meeting",
  "requester": "Youth Society",
  "category": "Resources"
}
```

---

#### Retrieve All Requests

```
GET /api/requests
```

Optional filter:

```
GET /api/requests?status=pending
```

---

#### Retrieve One Request

```
GET /api/requests/<request_id>
```

Example:

```
GET /api/requests/REQ-001
```

---

#### Update Request Status

```
PUT /api/requests/<request_id>
```

Example request body:

```json
{
  "status": "approved",
  "approval_notes": "Approved for Sabbath program."
}
```

Valid statuses:

* `pending`
* `approved`
* `rejected`

---

## Installation

### Requirements

* Python 3.9+
* Flask
* Requests

Install dependencies:

```bash
pip install flask requests
```

---

## Running the System

### 1. Start the Microservice

```bash
python microservice.py
```

The API will run at:

```
http://localhost:5000
```

---

### 2. Start the Web Application

Open a second terminal and run:

```bash
python church_web.py
```

The web interface will run at:

```
http://localhost:8000
```

---

### 3. Open the Application

In your browser, go to:

```
http://localhost:8000
```

---

## User Roles

### Department Leader

* Submit new requests
* View requests submitted by their department

### First Elder

* View all requests
* Approve or reject requests
* Add approval notes

### Pastor (Monitor)

* View all requests
* Monitor system activity

---

## Example Workflow

1. A **department leader** submits a request through the web interface.
2. The request is sent to the **microservice** via HTTP.
3. The **First Elder** reviews the request.
4. The elder **approves or rejects** it.
5. The **Pastor** can monitor the system status.

---

## Project Structure

```
project-folder/
│
├── microservice.py
├── church_web.py
├── church_management.py
├── README.md
│
├── templates/
│   ├── home.html
│   ├── department.html
│   ├── elder.html
│   ├── review.html
│   └── pastor.html
```

---

## Future Improvements

* Persistent database (SQLite or PostgreSQL)
* Authentication and user roles
* Activity log microservice
* Improved UI with Bootstrap
* API documentation using OpenAPI / Swagger

---

## Authors

CS361 – Group 5
Octavio Bernard
Thomas (Team Member)

---

## License

This project is intended for **educational purposes**.

