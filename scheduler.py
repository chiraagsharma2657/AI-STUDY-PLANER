"""
AI Scheduling Engine for the Study Planner.
Uses priority scoring and intelligent allocation to generate optimized study timetables.
"""

from datetime import date, timedelta
from collections import defaultdict


def calculate_priority_score(subject):
    """
    AI-based priority scoring algorithm.
    Considers urgency (days until exam), difficulty, and remaining workload.
    Returns a score where HIGHER = more urgent/needs more attention.
    """
    days_left = subject.days_until_exam
    remaining = subject.remaining_chapters

    if remaining == 0:
        return 0  # Subject is complete

    # Urgency factor: fewer days = higher urgency (exponential)
    if days_left == 0:
        urgency = 100
    elif days_left <= 3:
        urgency = 80
    elif days_left <= 7:
        urgency = 60
    elif days_left <= 14:
        urgency = 40
    elif days_left <= 30:
        urgency = 25
    else:
        urgency = max(5, 50 / (days_left / 7))

    # Difficulty weight: harder subjects need more time per chapter
    difficulty_weight = 1.0 + (subject.difficulty - 1) * 0.3  # 1.0 to 2.2

    # Workload pressure: chapters remaining per day available
    if days_left > 0:
        workload_pressure = (remaining / days_left) * 20
    else:
        workload_pressure = remaining * 30

    # Progress penalty: less progress = higher priority
    progress_ratio = subject.completion_percentage / 100
    progress_penalty = (1 - progress_ratio) * 15

    score = (urgency * 0.4 +
             difficulty_weight * 10 * 0.2 +
             workload_pressure * 0.25 +
             progress_penalty * 0.15)

    return round(score, 2)


def allocate_hours(subjects, total_daily_hours):
    """
    Distribute daily study hours across subjects proportionally to their priority scores.
    Caps per-subject hours at 2.5h to prevent burnout.
    Returns a dict of {subject_name: hours_per_day}.
    """
    scores = {}
    for s in subjects:
        score = calculate_priority_score(s)
        if score > 0:
            scores[s.name] = score

    if not scores:
        return {}

    total_score = sum(scores.values())
    subject_count = len(scores)
    max_per_subject = min(2.5, total_daily_hours / max(subject_count, 1))
    min_per_subject = 0.5

    allocation = {}
    for name, score in scores.items():
        raw = (score / total_score) * total_daily_hours
        allocation[name] = max(min_per_subject, min(max_per_subject, round(raw, 2)))

    # Normalize so total doesn't exceed daily hours
    alloc_total = sum(allocation.values())
    if alloc_total > total_daily_hours:
        factor = total_daily_hours / alloc_total
        allocation = {k: max(min_per_subject, round(v * factor, 2))
                      for k, v in allocation.items()}

    return allocation


def generate_schedule(profile, num_days=7):
    """
    Generate a balanced day-by-day study schedule.
    - Stops scheduling a subject BEFORE its exam date (exam day = no study)
    - Spreads chapters evenly across available days
    - Caps subjects per day at 3, rotates lower-priority ones
    - Marks exam days and last-prep days
    """
    active_subjects = [s for s in profile.subjects if s.remaining_chapters > 0]
    if not active_subjects:
        return []

    schedule = []
    sim_progress = {s.name: s.current_progress for s in active_subjects}

    # Pre-calculate even spread: chapters per study day BEFORE the exam
    subject_plan = {}
    for s in active_subjects:
        available_days = 0
        for d in range(num_days):
            current = date.today() + timedelta(days=d)
            # Stop before exam date — exam day is not a study day
            if current >= s.exam_date:
                break
            dow = current.weekday()
            if profile.study_days_per_week < 7:
                skip_days = 7 - profile.study_days_per_week
                if dow >= (7 - skip_days):
                    continue
            available_days += 1
        available_days = max(1, available_days)
        remaining = s.chapters - s.current_progress
        subject_plan[s.name] = {
            "chapters_per_day": round(remaining / available_days, 1),
            "total_remaining": remaining,
            "available_days": available_days,
        }

    for day_offset in range(num_days):
        current_date = date.today() + timedelta(days=day_offset)
        day_name = current_date.strftime("%A")
        tomorrow = current_date + timedelta(days=1)

        # Check if any subject has exam TODAY
        exams_today = [s for s in profile.subjects if s.exam_date == current_date]
        if exams_today:
            exam_names = ", ".join(s.name for s in exams_today)
            schedule.append({
                "date": current_date,
                "day_name": day_name,
                "sessions": [],
                "total_hours": 0,
                "is_rest_day": False,
                "is_exam_day": True,
                "exam_subjects": exam_names,
            })
            continue

        day_of_week = current_date.weekday()
        if profile.study_days_per_week < 7:
            skip_days = 7 - profile.study_days_per_week
            if day_of_week >= (7 - skip_days):
                schedule.append({
                    "date": current_date,
                    "day_name": day_name,
                    "sessions": [],
                    "total_hours": 0,
                    "is_rest_day": True
                })
                continue

        # Only include subjects whose exam is AFTER today
        day_subjects = []
        for s in active_subjects:
            remaining = s.chapters - sim_progress[s.name]
            if remaining > 0 and current_date < s.exam_date:
                day_subjects.append(s)

        # Check which subjects have exam TOMORROW (last prep day)
        exam_tomorrow = [s.name for s in day_subjects if s.exam_date == tomorrow]

        if not day_subjects:
            schedule.append({
                "date": current_date,
                "day_name": day_name,
                "sessions": [],
                "total_hours": 0,
                "is_rest_day": False
            })
            continue

        # Pick max 3 subjects per day; rotate lower-priority ones
        scored = sorted(day_subjects,
                        key=lambda s: calculate_priority_score(s), reverse=True)
        max_per_day = 3

        if len(scored) <= max_per_day:
            top_subjects = scored
        else:
            critical = [s for s in scored if calculate_priority_score(s) >= 25]
            others = [s for s in scored if calculate_priority_score(s) < 25]
            crit_slots = min(len(critical), max_per_day)
            remain_slots = max_per_day - crit_slots

            top_subjects = critical[:crit_slots]
            if remain_slots > 0 and others:
                start = day_offset % len(others)
                for i in range(min(remain_slots, len(others))):
                    top_subjects.append(others[(start + i) % len(others)])

        # Subjects with exam tomorrow get priority
        top_subjects.sort(key=lambda s: (s.name in exam_tomorrow, calculate_priority_score(s)), reverse=True)

        allocation = allocate_hours(top_subjects, profile.daily_study_hours)

        sessions = []
        for s in top_subjects:
            hours = allocation.get(s.name, 0)
            if hours <= 0:
                continue

            score = calculate_priority_score(s)
            is_last_day = s.name in exam_tomorrow
            if is_last_day:
                priority = "LAST DAY"
            elif score >= 40:
                priority = "CRITICAL"
            elif score >= 25:
                priority = "HIGH"
            elif score >= 15:
                priority = "MEDIUM"
            else:
                priority = "LOW"

            plan = subject_plan[s.name]
            remaining = s.chapters - sim_progress[s.name]
            chapters_per_hour = max(0.3, 1.5 - (s.difficulty - 1) * 0.25)
            max_by_time = hours * chapters_per_hour
            even_spread = plan["chapters_per_day"]
            chapters_today = min(remaining, even_spread, max_by_time)
            chapters_today = round(chapters_today, 1)
            chapters_today = max(0.5, chapters_today)
            chapters_today = min(chapters_today, remaining)

            start_ch = int(sim_progress[s.name]) + 1
            end_ch = int(sim_progress[s.name] + chapters_today)
            end_ch = max(start_ch, end_ch)

            if start_ch == end_ch:
                chapter_label = f"Ch {start_ch}"
            else:
                chapter_label = f"Ch {start_ch}-{end_ch}"
            if is_last_day:
                chapter_label += " (REVISION)"

            sim_progress[s.name] += chapters_today

            sessions.append({
                "subject": s.name,
                "hours": round(hours, 1),
                "chapters": chapter_label,
                "priority": priority,
                "score": 999 if is_last_day else score
            })

        sessions.sort(key=lambda x: x["score"], reverse=True)

        total = sum(sess["hours"] for sess in sessions)
        schedule.append({
            "date": current_date,
            "day_name": day_name,
            "sessions": sessions,
            "total_hours": round(total, 1),
            "is_rest_day": False,
            "exam_tomorrow": exam_tomorrow if exam_tomorrow else None,
        })

    return schedule


def get_study_tips(subjects):
    """Generate AI-based study tips based on subject analysis."""
    tips = []

    urgent = [s for s in subjects if s.days_until_exam <= 7 and s.remaining_chapters > 0]
    if urgent:
        names = ", ".join(s.name for s in urgent)
        tips.append(f"URGENT: {names} have exams within 7 days! Focus maximum effort here.")

    hard_behind = [s for s in subjects
                   if s.difficulty >= 4 and s.completion_percentage < 50]
    if hard_behind:
        names = ", ".join(s.name for s in hard_behind)
        tips.append(f"WARNING: {names} are difficult subjects with low progress. "
                    "Consider longer study sessions for these.")

    good_progress = [s for s in subjects if s.completion_percentage >= 75]
    if good_progress:
        names = ", ".join(s.name for s in good_progress)
        tips.append(f"GREAT PROGRESS: {names} are nearly complete! "
                    "Focus on revision and practice problems.")

    overloaded = [s for s in subjects
                  if s.days_until_exam > 0 and
                  s.remaining_chapters / s.days_until_exam > 3]
    if overloaded:
        names = ", ".join(s.name for s in overloaded)
        tips.append(f"OVERLOAD RISK: {names} have too many chapters per day remaining. "
                    "Prioritize key topics and focus on high-weightage areas.")

    if not tips:
        tips.append("You're on track! Keep up the consistent study schedule.")

    tips.append("TIP: Study difficult subjects when you're most alert (usually morning).")
    tips.append("TIP: Use active recall and spaced repetition for better retention.")

    return tips
