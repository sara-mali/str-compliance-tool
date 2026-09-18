from flask import Blueprint, render_template, request

assessment_bp = Blueprint("assessment", __name__)


@assessment_bp.route("/check")
def questionnaire():
    return render_template("questionnaire.html")


@assessment_bp.route("/results", methods=["POST"])
def results():
    primary_residence = request.form.get("primary_residence")
    rental_type = request.form.get("rental_type")
    guest_count = request.form.get("guest_count")

    if primary_residence == "yes":
        status = "Likely eligible, pending requirements"
        status_class = "status-positive"
        explanation = (
            "Based on this demonstration rule set, the property appears to meet "
            "the primary-residence condition. Permit and local requirements may still apply."
        )
    else:
        status = "Unable to determine eligibility"
        status_class = "status-neutral"
        explanation = (
            "This demonstration cannot confirm eligibility because the property "
            "is not identified as a primary residence."
        )

    return render_template(
        "results.html",
        status=status,
        status_class=status_class,
        explanation=explanation,
        rental_type=rental_type,
        guest_count=guest_count,
    )