
import argparse
import json
import logging

from database.notification_repository import (
    create_notification_indexes
)

from services.daily_notification_service import (
    process_student_notification,
    run_daily_notifications,
    is_daily_job_enabled
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def main():

    parser = argparse.ArgumentParser(
        description=(
            "StudyFlow AI daily email notification job"
        )
    )

    parser.add_argument(
        "--send",
        action="store_true",
        help="Enable actual email delivery."
    )

    parser.add_argument(
        "--student-id",
        type=str,
        default=None,
        help="Process only one student for testing."
    )

    args = parser.parse_args()

    dry_run = not args.send

    if args.send and not is_daily_job_enabled():

        print(
            "Daily email job is disabled. "
            "Check DAILY_EMAIL_JOB_ENABLED."
        )

        return 1

    if args.send:
        create_notification_indexes()

    print("=" * 55)
    print("STUDYFLOW AI - DAILY EMAIL JOB")
    print("=" * 55)

    print(
        "Mode:",
        "DRY RUN" if dry_run else "LIVE SEND"
    )

    if args.student_id:

        result = process_student_notification(
            student_id=args.student_id,
            dry_run=dry_run
        )

    else:

        result = run_daily_notifications(
            dry_run=dry_run
        )

    print(
        json.dumps(
            result,
            indent=4,
            default=str
        )
    )

    print("\nDaily email job completed.")

    if (
        result.get("errors", 0) > 0
        or result.get("status") in {
            "failed",
            "unknown",
            "disabled"
        }
        or result.get("failed", 0) > 0
        or result.get("unknown", 0) > 0
        or result.get("history_updated") is False
    ):
        return 1

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
