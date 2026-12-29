
import math


RISK_SCORES = {
    "Low": 20,
    "Medium": 60,
    "High": 100
}


def calculate_topic_priority(
    days_to_exam,
    completion,
    risk_level,
    difficulty,
    estimated_hours
):

    if days_to_exam < 0:
        raise ValueError("Exam date has passed")

    if not 0 <= completion <= 100:
        raise ValueError("Invalid completion percentage")

    if not 1 <= difficulty <= 5:
        raise ValueError("Invalid difficulty")

    if estimated_hours <= 0:
        raise ValueError("Estimated hours must be positive")

    if risk_level not in RISK_SCORES:
        raise ValueError("Invalid risk level")

    if completion == 100:
        return 0.0

    # Exam urgency
    urgency = max(
        0,
        100 * (1 - days_to_exam / 30)
    )

    # Remaining syllabus
    remaining_syllabus = 100 - completion

    # Academic risk
    risk_score = RISK_SCORES[risk_level]

    # Topic difficulty
    difficulty_score = difficulty * 20

    # Remaining workload
    remaining_hours = estimated_hours * (
        1 - completion / 100
    )

    effort_score = min(
        100,
        remaining_hours * 10
    )

    # Weighted priority calculation
    priority = (
        0.30 * urgency
        + 0.25 * remaining_syllabus
        + 0.20 * risk_score
        + 0.15 * difficulty_score
        + 0.10 * effort_score
    )

    return round(priority, 2)


def generate_topic_plan(topics, available_hours):

    if available_hours < 0:
        raise ValueError("Available hours cannot be negative")

    plan = []

    for topic in topics:

        priority = calculate_topic_priority(
            days_to_exam=topic["days_to_exam"],
            completion=topic["completion"],
            risk_level=topic["risk_level"],
            difficulty=topic["difficulty"],
            estimated_hours=topic["estimated_hours"]
        )

        # Skip completed topics
        if topic["completion"] == 100:
            continue

        remaining_hours = (
            topic["estimated_hours"]
            * (1 - topic["completion"] / 100)
        )

        plan.append({
            **topic,
            "priority_score": priority,
            "remaining_minutes": math.ceil(
                remaining_hours * 60
            ),
            "allocated_minutes": 0
        })

    # Sort topics by priority
    plan.sort(
        key=lambda x: (
            -x["priority_score"],
            x["days_to_exam"]
        )
    )

    available_minutes = int(available_hours * 60)

    # Allocate time proportionally to priority
    while available_minutes > 0:

        active_topics = [
            topic for topic in plan
            if topic["allocated_minutes"]
            < topic["remaining_minutes"]
        ]

        if not active_topics:
            break

        total_priority = sum(
            topic["priority_score"]
            for topic in active_topics
        )

        if total_priority <= 0:
            break

        budget = available_minutes

        for topic in active_topics:

            share = max(
                1,
                int(
                    budget
                    * topic["priority_score"]
                    / total_priority
                )
            )

            remaining = (
                topic["remaining_minutes"]
                - topic["allocated_minutes"]
            )

            allocated = min(
                share,
                remaining,
                available_minutes
            )

            topic["allocated_minutes"] += allocated
            available_minutes -= allocated

            if available_minutes == 0:
                break

    for topic in plan:

        topic["recommended_hours"] = round(
            topic["allocated_minutes"] / 60,
            2
        )

        topic["unallocated_minutes"] = (
            topic["remaining_minutes"]
            - topic["allocated_minutes"]
        )

    return plan

if __name__ == "__main__":

    import json

    try:

        topics = []

        number_of_topics = int(
            input("Enter number of topics: ")
        )

        if number_of_topics <= 0:
            raise ValueError("Enter at least one topic")

        for i in range(number_of_topics):

            print(f"\nEnter details for topic {i + 1}")

            topic = {
                "subject_name": input(
                    "Subject name: "
                ),
                "module_name": input(
                    "Module name: "
                ),
                "topic_name": input(
                    "Topic name: "
                ),
                "days_to_exam": int(input(
                    "Days until exam: "
                )),
                "completion": float(input(
                    "Completion percentage: "
                )),
                "risk_level": input(
                    "Risk level (Low/Medium/High): "
                ).strip().title(),
                "difficulty": int(input(
                    "Difficulty (1-5): "
                )),
                "estimated_hours": float(input(
                    "Estimated study hours: "
                ))
            }

            topics.append(topic)

        available_hours = float(input(
            "\nTotal available study hours: "
        ))

        result = generate_topic_plan(
            topics,
            available_hours
        )

        print("\nGenerated Topic-Wise Study Plan:\n")

        print(json.dumps(result, indent=4))

        total_minutes = sum(
            topic["allocated_minutes"]
            for topic in result
        )

        print(
            "\nTotal allocated hours:",
            round(total_minutes / 60, 2)
        )

        print(
            "Available hours:",
            available_hours
        )

    except Exception as e:

        print("\nError:", str(e))
