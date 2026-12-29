
import math

RISK_SCORES = {
    "Low": 20,
    "Medium": 60,
    "High": 100
}


def calculate_priority(subject):

    risk = RISK_SCORES[subject["risk_level"]]

    syllabus = 100 - subject["syllabus_completion"]

    urgency = max(
        0, 100 * (1 - subject["days_to_exam"] / 30)
    )

    difficulty = subject["difficulty"] * 20

    priority = (
        0.35 * risk
        + 0.25 * syllabus
        + 0.25 * urgency
        + 0.15 * difficulty
    )

    return round(priority, 2)


def allocate_study_hours(subjects, available_hours):

    if not subjects:
        return []

    if not math.isfinite(available_hours) or available_hours < 0:
        raise ValueError("Invalid available hours")

    results = []

    for subject in subjects:

        results.append({
            "subject": subject["subject"],
            "risk_level": subject["risk_level"],
            "priority_score": calculate_priority(subject)
        })

    total_priority = sum(
        subject["priority_score"]
        for subject in results
    )

    total_blocks = int(available_hours * 4)

    raw_blocks = [
        subject["priority_score"]
        / total_priority * total_blocks
        for subject in results
    ]

    blocks = [int(value) for value in raw_blocks]

    remaining = total_blocks - sum(blocks)

    order = sorted(
        range(len(results)),
        key=lambda i: raw_blocks[i] - blocks[i],
        reverse=True
    )

    for i in order[:remaining]:
        blocks[i] += 1

    for i, subject in enumerate(results):

        subject["recommended_hours"] = blocks[i] / 4

    results.sort(
        key=lambda x: x["priority_score"],
        reverse=True
    )

    return results
