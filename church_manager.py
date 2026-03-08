# Church Department Interaction Manager Prototype
# Adapted to use the Request Management Microservice

import requests

BASE_URL = "http://localhost:5000/api/requests"

activity_log = []

departments = [
    "Elders Corp",
    "Deacon Department",
    "Deaconess Department",
    "Sabbath School",
    "Missionary Work",
    "Youth Society",
    "Women Department"
]


def pause():
    input("\nPress Enter to continue...")


def role_selection():
    while True:
        print("\n--- CHURCH INTERACTION MANAGER ---")
        print("1. First Elder")
        print("2. Department Leader")
        print("3. Pastor (Monitor)")
        print("4. Exit")

        choice = input("Choose role: ")

        if choice == "1":
            elder_menu()
        elif choice == "2":
            department_menu()
        elif choice == "3":
            pastor_view()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")


# ---------- API Helpers ----------
def create_request(title, description, requester, category):
    payload = {
        "title": title,
        "description": description,
        "requester": requester,
        "category": category
    }
    return requests.post(BASE_URL, json=payload, timeout=5)


def get_all_requests():
    return requests.get(BASE_URL, timeout=5)


def get_requests_by_department(dept):
    return requests.get(BASE_URL, params={"requester": dept}, timeout=5)


def get_single_request(request_id):
    return requests.get(f"{BASE_URL}/{request_id}", timeout=5)


def update_request_status(request_id, status, notes=None):
    payload = {
        "status": status,
        "approval_notes": notes
    }
    return requests.put(f"{BASE_URL}/{request_id}", json=payload, timeout=5)


# ---------- Department Leader ----------
def department_menu():
    print("\nSelect Department:")
    for i, d in enumerate(departments, 1):
        print(f"{i}. {d}")

    try:
        dept = departments[int(input("Choice: ")) - 1]
    except:
        print("Invalid choice.")
        return

    while True:
        print(f"\n--- {dept} MENU ---")
        print("1. Submit Request")
        print("2. View Requests")
        print("3. Back")

        choice = input("Choice: ")

        if choice == "1":
            submit_request(dept)
        elif choice == "2":
            view_department_requests(dept)
        elif choice == "3":
            break
        else:
            print("Invalid choice.")


def submit_request(dept):
    print("\nRequest Type:")
    print("1. Event Support")
    print("2. Resources")
    print("3. Schedule Coordination")
    print("4. General")

    types = ["Event Support", "Resources", "Schedule Coordination", "General"]

    try:
        rtype = types[int(input("Choice: ")) - 1]
    except:
        print("Invalid choice.")
        return

    title = input("Enter request title: ").strip()
    description = input("Enter description: ").strip()

    try:
        response = create_request(
            title=title,
            description=description,
            requester=dept,
            category=rtype
        )

        if response.status_code == 201:
            data = response.json()
            activity_log.append(f"Request submitted by {dept}: {data['request_id']}")
            print(f"Request submitted successfully. ID: {data['request_id']}")
        else:
            print("Error submitting request:")
            print(response.json().get("error", "Unknown error"))
    except requests.exceptions.RequestException as e:
        print("Could not connect to microservice.")
        print(f"Details: {e}")

    pause()


def view_department_requests(dept):
    print(f"\nRequests for {dept}:")

    try:
        response = get_requests_by_department(dept)

        if response.status_code == 200:
            data = response.json()
            reqs = data.get("requests", [])

            if not reqs:
                print("No requests found.")
            else:
                for r in reqs:
                    print(f"\nID: {r['request_id']}")
                    print(f"Title: {r['title']}")
                    print(f"Category: {r['category']}")
                    print(f"Status: {r['status']}")
                    print(f"Description: {r['description']}")
                    if r["approval_notes"]:
                        print(f"Notes: {r['approval_notes']}")
        else:
            print("Error retrieving requests.")
            print(response.json().get("error", "Unknown error"))
    except requests.exceptions.RequestException as e:
        print("Could not connect to microservice.")
        print(f"Details: {e}")

    pause()

# ---------- First Elder ----------
def elder_menu():
    while True:
        print("\n--- FIRST ELDER MENU ---")
        print("1. View Requests")
        print("2. Review Request")
        print("3. View Activity Log")
        print("4. Back")

        choice = input("Choice: ")

        if choice == "1":
            list_requests()
        elif choice == "2":
            review_request()
        elif choice == "3":
            show_activity()
        elif choice == "4":
            break
        else:
            print("Invalid choice.")


def list_requests():
    try:
        response = get_all_requests()

        if response.status_code == 200:
            data = response.json()
            reqs = data.get("requests", [])

            if not reqs:
                print("No requests available.")
            else:
                for r in reqs:
                    print(
                        f"{r['request_id']}: "
                        f"{r['requester']} - {r['category']} - "
                        f"{r['title']} ({r['status']})"
                    )
        else:
            print("Error retrieving requests.")
            print(response.json().get("error", "Unknown error"))
    except requests.exceptions.RequestException as e:
        print("Could not connect to microservice.")
        print(f"Details: {e}")

    pause()


def review_request():
    try:
        response = get_all_requests()

        if response.status_code != 200:
            print("Error retrieving requests.")
            pause()
            return

        reqs = response.json().get("requests", [])
        if not reqs:
            print("No requests to review.")
            pause()
            return

        print("\nAvailable Requests:")
        for r in reqs:
            print(f"{r['request_id']}: {r['requester']} - {r['category']} ({r['status']})")

        request_id = input("Enter request ID to review: ").strip().upper()

        single_response = get_single_request(request_id)
        if single_response.status_code != 200:
            print("Request not found.")
            pause()
            return

        r = single_response.json()

        print("\nTitle:", r["title"])
        print("Department:", r["requester"])
        print("Category:", r["category"])
        print("Description:", r["description"])
        print("Current Status:", r["status"])

        print("\n1. Approve")
        print("2. Reject")
        decision = input("Choice: ").strip()

        notes = input("Optional approval/rejection notes: ").strip()
        if notes == "":
            notes = None

        if decision == "1":
            update_response = update_request_status(request_id, "approved", notes)
            if update_response.status_code == 200:
                activity_log.append(f"Request {request_id} approved")
                print("Request approved.")
            else:
                print("Error updating request.")
                print(update_response.json().get("error", "Unknown error"))
        elif decision == "2":
            update_response = update_request_status(request_id, "rejected", notes)
            if update_response.status_code == 200:
                activity_log.append(f"Request {request_id} rejected")
                print("Request rejected.")
            else:
                print("Error updating request.")
                print(update_response.json().get("error", "Unknown error"))
        else:
            print("Invalid choice.")
    except requests.exceptions.RequestException as e:
        print("Could not connect to microservice.")
        print(f"Details: {e}")

    pause()


def show_activity():
    print("\nActivity Log:")
    if not activity_log:
        print("No activity recorded.")
    else:
        for entry in activity_log:
            print("-", entry)
    pause()


# ---------- Pastor Monitor ----------
def pastor_view():
    print("\n--- PASTOR MONITOR VIEW ---")

    try:
        response = get_all_requests()

        if response.status_code == 200:
            reqs = response.json().get("requests", [])
            if not reqs:
                print("No requests found.")
            else:
                for r in reqs:
                    print(
                        f"{r['requester']} - {r['category']} - "
                        f"{r['title']} - {r['status']}"
                    )
        else:
            print("Error retrieving requests.")
            print(response.json().get("error", "Unknown error"))
    except requests.exceptions.RequestException as e:
        print("Could not connect to microservice.")
        print(f"Details: {e}")

    pause()


# ---------- Start Program ----------
if __name__ == "__main__":
    role_selection()
    print("Goodbye!")