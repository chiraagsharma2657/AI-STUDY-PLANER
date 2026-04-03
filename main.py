"""
AI-Powered Study Planner
========================
An intelligent study scheduling system that helps students create personalized
and efficient study schedules based on subjects, available time, and exam deadlines.

Uses AI-based priority scoring to analyze urgency, difficulty, and workload,
then generates a balanced timetable for optimal time management.
"""

import os
import sys
from datetime import date, datetime

from models import Subject, StudentProfile
from scheduler import (
    calculate_priority_score,
    generate_schedule,
    get_study_tips,
)
from display import (
    format_schedule,
    format_subject_summary,
    format_tips,
    format_priority_analysis,
    export_schedule_to_file,
)


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    banner = r"""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║            🎓  AI-POWERED STUDY PLANNER  🎓                 ║
    ║                                                              ║
    ║     Smart scheduling for better exam preparation             ║
    ║     Powered by AI priority analysis & optimization           ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def get_valid_input(prompt, input_type=str, min_val=None, max_val=None, allow_empty=False):
    """Get validated input from the user."""
    while True:
        try:
            value = input(prompt).strip()
            if allow_empty and value == "":
                return None
            if input_type == int:
                value = int(value)
            elif input_type == float:
                value = float(value)
            if min_val is not None and value < min_val:
                print(f"  ⚠  Value must be at least {min_val}. Try again.")
                continue
            if max_val is not None and value > max_val:
                print(f"  ⚠  Value must be at most {max_val}. Try again.")
                continue
            return value
        except ValueError:
            print(f"  ⚠  Invalid input. Please enter a valid {input_type.__name__}.")
        except KeyboardInterrupt:
            print("\n")
            return None


def get_date_input(prompt):
    """Get a valid date from the user."""
    while True:
        try:
            date_str = input(prompt).strip()
            parsed = datetime.strptime(date_str, "%Y-%m-%d").date()
            if parsed < date.today():
                print("  ⚠  Date cannot be in the past. Try again.")
                continue
            return parsed
        except ValueError:
            print("  ⚠  Invalid date format. Use YYYY-MM-DD (e.g., 2026-05-15).")
        except KeyboardInterrupt:
            print("\n")
            return None


def setup_profile():
    """Interactive setup for the student profile."""
    print("\n" + "=" * 60)
    print("  📝  STUDENT PROFILE SETUP")
    print("=" * 60 + "\n")

    name = get_valid_input("  Enter your name: ")
    if not name:
        name = "Student"

    daily_hours = get_valid_input(
        "  Hours available for study per day (1-16): ",
        float, 1, 16
    )

    study_days = get_valid_input(
        "  Study days per week (1-7, default 7): ",
        int, 1, 7
    )

    session_length = get_valid_input(
        "  Preferred session length in hours (0.5-4, default 1.5): ",
        float, 0.5, 4
    )
    if session_length is None:
        session_length = 1.5

    profile = StudentProfile(
        name=name,
        daily_study_hours=daily_hours,
        study_days_per_week=study_days if study_days else 7,
        preferred_session_length=session_length,
    )

    print(f"\n  ✅  Profile created for {profile.name}!")
    print(f"      {profile.daily_study_hours}h/day, "
          f"{profile.study_days_per_week} days/week")

    return profile


def add_subject(profile):
    """Add a new subject to the profile."""
    print("\n" + "-" * 50)
    print("  📚  ADD NEW SUBJECT")
    print("-" * 50 + "\n")

    name = get_valid_input("  Subject name: ")
    if not name:
        return

    difficulty = get_valid_input(
        "  Difficulty level (1=Easy, 2=Moderate, 3=Medium, 4=Hard, 5=Very Hard): ",
        int, 1, 5
    )

    exam_date = get_date_input("  Exam date (YYYY-MM-DD): ")
    if not exam_date:
        return

    chapters = get_valid_input(
        "  Total number of chapters/topics: ",
        int, 1, 200
    )

    progress = get_valid_input(
        "  Chapters already completed (0 if none): ",
        int, 0, chapters
    )
    if progress is None:
        progress = 0

    subject = Subject(name, difficulty, exam_date, chapters, progress)
    profile.add_subject(subject)

    print(f"\n  ✅  Added '{name}' - {subject.remaining_chapters} chapters remaining, "
          f"{subject.days_until_exam} days until exam.")


def add_subjects_loop(profile):
    """Keep adding subjects until the user is done."""
    while True:
        add_subject(profile)
        if not profile.subjects:
            print("  ⚠  You need at least one subject to generate a schedule.")
            continue

        another = input("\n  Add another subject? (y/n): ").strip().lower()
        if another != "y":
            break


def show_main_menu():
    """Display the main menu and return user's choice."""
    print("\n" + "=" * 60)
    print("  📋  MAIN MENU")
    print("=" * 60)
    print("""
  1. 📅  Generate Study Schedule
  2. 📊  View Subject Overview
  3. 🧠  View AI Priority Analysis
  4. 💡  Get Study Recommendations
  5. 📚  Add Another Subject
  6. ✏️   Update Subject Progress
  7. 💾  Export Schedule to File
  8. 🔄  Regenerate with Different Duration
  9. ❌  Exit
    """)
    return get_valid_input("  Choose an option (1-9): ", int, 1, 9)


def update_progress(profile):
    """Update the progress of an existing subject."""
    if not profile.subjects:
        print("  ⚠  No subjects added yet.")
        return

    print("\n  Your subjects:")
    for i, s in enumerate(profile.subjects, 1):
        print(f"  {i}. {s.name} - {s.current_progress}/{s.chapters} completed")

    idx = get_valid_input(
        f"\n  Select subject (1-{len(profile.subjects)}): ",
        int, 1, len(profile.subjects)
    )
    if idx is None:
        return

    subject = profile.subjects[idx - 1]
    new_progress = get_valid_input(
        f"  New chapters completed for {subject.name} (0-{subject.chapters}): ",
        int, 0, subject.chapters
    )
    if new_progress is not None:
        subject.current_progress = new_progress
        print(f"  ✅  Updated {subject.name}: {subject.completion_percentage}% complete.")


def run_demo():
    """Run with demo data for quick testing."""
    print("\n  🎮  Loading demo data...")

    profile = StudentProfile("Demo Student", daily_study_hours=6, study_days_per_week=6)

    demo_subjects = [
        Subject("Mathematics", 5, date(2026, 4, 20), 15, 3),
        Subject("Physics", 4, date(2026, 4, 18), 12, 5),
        Subject("Chemistry", 3, date(2026, 4, 25), 10, 2),
        Subject("English", 2, date(2026, 5, 2), 8, 4),
        Subject("Computer Science", 3, date(2026, 4, 22), 14, 6),
    ]

    for s in demo_subjects:
        profile.add_subject(s)

    print(f"  ✅  Loaded {len(demo_subjects)} subjects for {profile.name}\n")
    return profile


def main():
    """Main application entry point."""
    clear_screen()
    print_banner()

    print("  How would you like to start?\n")
    print("  1. 📝  Set up new profile")
    print("  2. 🎮  Use demo data")
    print("  3. ❌  Exit\n")

    choice = get_valid_input("  Choose (1-3): ", int, 1, 3)

    if choice == 3 or choice is None:
        print("\n  Goodbye! Happy studying! 📖\n")
        return

    if choice == 2:
        profile = run_demo()
    else:
        profile = setup_profile()
        print("\n  Now let's add your subjects.\n")
        add_subjects_loop(profile)

    # Show initial overview
    print(format_subject_summary(profile.subjects))

    # Generate initial schedule
    current_schedule = None
    schedule_days = 7

    while True:
        choice = show_main_menu()

        if choice is None or choice == 9:
            print("\n  Goodbye! Happy studying! 📖\n")
            break

        elif choice == 1:
            print("\n  🤖  AI is analyzing your subjects and generating schedule...")
            current_schedule = generate_schedule(profile, schedule_days)
            print(format_schedule(current_schedule))

        elif choice == 2:
            print(format_subject_summary(profile.subjects))

        elif choice == 3:
            print(format_priority_analysis(profile.subjects, calculate_priority_score))

        elif choice == 4:
            tips = get_study_tips(profile.subjects)
            print(format_tips(tips))

        elif choice == 5:
            add_subject(profile)

        elif choice == 6:
            update_progress(profile)

        elif choice == 7:
            if current_schedule is None:
                print("\n  ⚠  Generate a schedule first (Option 1).")
                continue
            tips = get_study_tips(profile.subjects)
            filepath = os.path.join(os.path.dirname(__file__), "study_plan.txt")
            export_schedule_to_file(current_schedule, profile.subjects, tips, filepath)
            print(f"\n  ✅  Schedule exported to: {filepath}")

        elif choice == 8:
            schedule_days = get_valid_input(
                "  Enter number of days to plan (1-30): ",
                int, 1, 30
            )
            if schedule_days:
                print(f"\n  🤖  Generating {schedule_days}-day schedule...")
                current_schedule = generate_schedule(profile, schedule_days)
                print(format_schedule(current_schedule))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Goodbye! Happy studying! 📖\n")
        sys.exit(0)
