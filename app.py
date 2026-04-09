try:
    from flask import Flask, request, jsonify
    from flask_cors import CORS
    import uuid
    import time
except Exception as e:
    print("IMPORT ERROR:", e)

# from db import add_application, get_all_applications, get_funds, update_funds
# from logic import process_applications
print("STARTING APP...")
app = Flask(__name__)
CORS(app)


# =========================
# APPLY (FORM SUBMIT)
# =========================
@app.route("/apply", methods=["POST"])
def apply():
    data = request.json

    application = {
        "id": str(uuid.uuid4()),

        # personal
        "name": data["personal"]["fullName"],
        "dob": data["personal"]["dateOfBirth"],
        "gender": data["personal"]["gender"],
        "category": data["personal"]["category"],
        "aadhaar": data["personal"]["aadhaarNumber"],
        "mobile": data["personal"]["mobileNumber"],
        "email": data["personal"]["email"],

        # address
        "address_line1": data["address"]["addressLine1"],
        "address_line2": data["address"]["addressLine2"],
        "city": data["address"]["city"],
        "state": data["address"]["state"],
        "pincode": data["address"]["pincode"],

        # education
        "institute_name": data["education"]["instituteName"],
        "course_name": data["education"]["courseName"],
        "year": data["education"]["year"],
        "roll_number": data["education"]["rollNumber"],
        "cgpa": float(data["education"]["percentage"]),
        "passing_year": int(data["education"]["passingYear"]),

        # financial
        "family_income": float(data["financial"]["familyIncome"]),
        "bank_account": data["financial"]["bankAccountNumber"],
        "ifsc": data["financial"]["ifscCode"],

        # docs (just placeholders for now)
        "aadhaar_doc": "",
        "income_doc": "",
        "marksheet_doc": "",
        "bank_doc": "",
        "caste_doc": "",
        "domicile_doc": "",
        "nationality_doc": "",

        # system
        "score": 0,
        "status": "pending",
        "amount_requested": 10000,
        "amount_allocated": 0,

        "timestamp": int(time.time()),
        "created_at": int(time.time()),
        "updated_at": int(time.time())
    }

    add_application(application)

    return jsonify({"message": "Application submitted"}), 200


# =========================
# GET APPLICATIONS
# =========================
@app.route("/applications", methods=["GET"])
def applications():
    apps = get_all_applications()
    return jsonify(apps)


# =========================
# PROCESS (SCORE + ALLOCATE)
# =========================
@app.route("/process", methods=["POST"])
def process():
    apps = get_all_applications()

    funds = get_funds()
    total_budget = funds["remaining_budget"]

    processed_apps, remaining = process_applications(apps, total_budget)

    # update DB
    for app in processed_apps:
        add_application(app)  # or update function if you have

    update_funds(remaining)

    return jsonify({
        "message": "Processing complete",
        "remaining_budget": remaining
    })


# =========================
# run
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)