from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

PASS_MARK_FINAL = 24     # Final mark out of 60
PASS_MARK_PREV = 20      # Previous exam pass mark (out of 50)
MIN_ATTENDANCE = 75      # Minimum attendance percentage


@app.route('/', methods=['GET', 'POST'])
def home():
    result = None

    if request.method == 'POST':
        attendance = float(request.form['attendance'])
        prev_mark = float(request.form['previous_mark'])
        study_hours = float(request.form['study_hours'])

        # -------------------------------
        # Rules
        # -------------------------------
        if prev_mark < PASS_MARK_PREV:
            status = "Fail ❌ (Low Previous Mark)"
            color = "red"
        elif attendance < MIN_ATTENDANCE and prev_mark < 45:
            status = "Fail ❌ (Low Attendance)"
            color = "red"
        elif prev_mark >= 45:
            status = "Pass ✅ (Good Previous Mark)"
            color = "green"
        else:
            # Weighted prediction (previous mark has higher importance)
            predicted_mark = (prev_mark * 1.2) + (study_hours * 0.7) + (attendance * 0.3)
            predicted_mark = min(predicted_mark, 60)

            if predicted_mark >= PASS_MARK_FINAL:
                status = "Pass ✅"
                color = "green"
            else:
                status = "Fail ❌"
                color = "red"

        result = {
            'status': status,
            'color': color,
            'attendance': attendance,
            'previous_mark': prev_mark,
            'study_hours': study_hours
        }

    return render_template('index.html', result=result)


@app.route('/suggestion', methods=['POST'])
def suggestion():
    """AJAX endpoint for dynamic improvement suggestions"""
    data = request.get_json()
    attendance = float(data['attendance'])
    prev_mark = float(data['previous_mark'])
    study_hours = float(data['study_hours'])

    suggestion_text, improved_values = get_suggestion(attendance, prev_mark, study_hours)
    return jsonify({'suggestion': suggestion_text, 'improved': improved_values})


def get_suggestion(attendance, prev_mark, study_hours):
    """Suggest how much to improve to pass and show achievable target values."""
    improved = {}

    if prev_mark < PASS_MARK_PREV:
        improved['previous_mark'] = PASS_MARK_PREV
        return (
            "Your previous exam mark is below 20. You must score at least 20 to pass.",
            improved
        )

    if attendance < MIN_ATTENDANCE and prev_mark < 45:
        improved['attendance'] = MIN_ATTENDANCE
        return (
            "Your attendance is below 75%. You must increase it above 75% to qualify for passing.",
            improved
        )

    if prev_mark >= 45:
        return ("You are already passing due to your good previous mark! 🎉", improved)

    # Weighted formula again
    current_score = (prev_mark * 1.2) + (study_hours * 0.7) + (attendance * 0.3)
    diff = PASS_MARK_FINAL - current_score

    if diff <= 0:
        return ("You are already passing! 🎉", improved)

    # Estimate improvements needed
    improve_prev = diff * 0.5
    improve_hours = diff * 0.3
    improve_attendance = diff * 0.2

    improved = {
        'previous_mark': round(prev_mark + improve_prev, 1),
        'study_hours': round(study_hours + improve_hours, 1),
        'attendance': round(min(attendance + improve_attendance, 100), 1)
    }

    suggestion_text = (
        f"To pass, try to reach around these values:\n"
        f"- Previous exam mark: {improved['previous_mark']} / 50\n"
        f"- Study hours per day: {improved['study_hours']}\n"
        f"- Attendance: {improved['attendance']}%\n"
        f"Focus mainly on your previous exam mark — it has higher importance."
    )

    return (suggestion_text, improved)


if __name__ == '__main__':
    app.run(debug=True)
