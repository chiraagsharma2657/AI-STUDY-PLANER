"""
Display and export utilities for the Study Planner.
Handles formatting schedules as tables and saving to files.
"""

import sys
import os
from datetime import date

# Enable UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


# Box-drawing characters for table borders
H_LINE = "─"
V_LINE = "│"
TL = "┌"
TR = "┐"
BL = "└"
BR = "┘"
T_DOWN = "┬"
T_UP = "┴"
T_RIGHT = "├"
T_LEFT = "┤"
CROSS = "┼"


def _pad(text, width):
    """Pad text to a given width."""
    return str(text).ljust(width)[:width]


def _center(text, width):
    """Center text in a given width."""
    return str(text).center(width)[:width]


def draw_table(headers, rows, col_widths=None):
    """Draw a formatted table with borders."""
    if not col_widths:
        col_widths = []
        for i, h in enumerate(headers):
            max_w = len(str(h))
            for row in rows:
                if i < len(row):
                    max_w = max(max_w, len(str(row[i])))
            col_widths.append(min(max_w + 2, 30))

    lines = []

    # Top border
    top = TL + T_DOWN.join(H_LINE * w for w in col_widths) + TR
    lines.append(top)

    # Header row
    header = V_LINE + V_LINE.join(
        _center(h, col_widths[i]) for i, h in enumerate(headers)
    ) + V_LINE
    lines.append(header)

    # Header separator
    sep = T_RIGHT + CROSS.join(H_LINE * w for w in col_widths) + T_LEFT
    lines.append(sep)

    # Data rows
    for row in rows:
        data = V_LINE + V_LINE.join(
            " " + _pad(row[i] if i < len(row) else "", col_widths[i] - 2) + " "
            for i in range(len(headers))
        ) + V_LINE
        lines.append(data)

    # Bottom border
    bottom = BL + T_UP.join(H_LINE * w for w in col_widths) + BR
    lines.append(bottom)

    return "\n".join(lines)


def format_schedule(schedule):
    """Format the full schedule as a readable string."""
    output = []
    output.append("\n" + "=" * 70)
    output.append("  📅  AI-GENERATED STUDY SCHEDULE")
    output.append("=" * 70)

    for day in schedule:
        output.append("")
        date_str = day["date"].strftime("%A, %B %d, %Y")

        if day.get("is_rest_day"):
            output.append(f"  {date_str}  [REST DAY]")
            output.append("  " + "-" * 40)
            continue

        if not day["sessions"]:
            output.append(f"  {date_str}  [NO SESSIONS]")
            output.append("  " + "-" * 40)
            continue

        output.append(f"  {date_str}  (Total: {day['total_hours']}h)")
        output.append("  " + "-" * 50)

        headers = ["Subject", "Hours", "Chapters", "Priority"]
        rows = []
        for sess in day["sessions"]:
            rows.append([
                sess["subject"],
                f"{sess['hours']}h",
                sess["chapters"],
                sess["priority"]
            ])

        table = draw_table(headers, rows, [18, 8, 14, 10])
        for line in table.split("\n"):
            output.append("  " + line)

    output.append("\n" + "=" * 70)
    return "\n".join(output)


def format_subject_summary(subjects):
    """Format a summary of all subjects and their status."""
    output = []
    output.append("\n" + "=" * 70)
    output.append("  📊  SUBJECT OVERVIEW")
    output.append("=" * 70 + "\n")

    headers = ["Subject", "Difficulty", "Exam Date", "Progress", "Days Left"]
    rows = []
    for s in subjects:
        diff_bar = "★" * s.difficulty + "☆" * (5 - s.difficulty)
        progress = f"{s.current_progress}/{s.chapters} ({s.completion_percentage}%)"
        days = str(s.days_until_exam) + "d"
        rows.append([s.name, diff_bar, str(s.exam_date), progress, days])

    table = draw_table(headers, rows, [18, 12, 14, 20, 10])
    output.append(table)
    return "\n".join(output)


def format_tips(tips):
    """Format study tips for display."""
    output = []
    output.append("\n" + "=" * 70)
    output.append("  💡  AI STUDY RECOMMENDATIONS")
    output.append("=" * 70 + "\n")
    for i, tip in enumerate(tips, 1):
        output.append(f"  {i}. {tip}")
    output.append("")
    return "\n".join(output)


def format_priority_analysis(subjects, calculate_priority_score):
    """Show detailed priority analysis for each subject."""
    output = []
    output.append("\n" + "=" * 70)
    output.append("  🧠  AI PRIORITY ANALYSIS")
    output.append("=" * 70 + "\n")

    scored = [(s, calculate_priority_score(s)) for s in subjects]
    scored.sort(key=lambda x: x[1], reverse=True)

    headers = ["Rank", "Subject", "Score", "Level"]
    rows = []
    for i, (s, score) in enumerate(scored, 1):
        if score >= 40:
            level = "CRITICAL"
        elif score >= 25:
            level = "HIGH"
        elif score >= 15:
            level = "MEDIUM"
        elif score > 0:
            level = "LOW"
        else:
            level = "DONE"
        rows.append([f"#{i}", s.name, f"{score:.1f}", level])

    table = draw_table(headers, rows, [6, 18, 10, 10])
    output.append(table)
    return "\n".join(output)


def export_schedule_to_file(schedule, subjects, tips, filepath):
    """Export the complete study plan to a text file."""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("AI STUDY PLANNER - GENERATED SCHEDULE\n")
        f.write(f"Generated on: {date.today().strftime('%B %d, %Y')}\n")
        f.write("=" * 70 + "\n\n")

        f.write(format_subject_summary(subjects))
        f.write("\n\n")
        f.write(format_schedule(schedule))
        f.write("\n\n")
        f.write(format_tips(tips))
        f.write("\n")

    return filepath
