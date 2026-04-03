"""
Data models for the AI Study Planner.
Defines Subject and StudentProfile classes.
"""

from datetime import date, datetime


class Subject:
    """Represents a subject the student needs to study."""

    def __init__(self, name, difficulty, exam_date, chapters, current_progress=0):
        """
        Args:
            name: Subject name (e.g., "Mathematics")
            difficulty: Difficulty level 1-5 (1=easy, 5=very hard)
            exam_date: Exam date as a date object
            chapters: Total number of chapters/topics
            current_progress: Chapters already completed (default 0)
        """
        self.name = name
        self.difficulty = max(1, min(5, difficulty))
        self.exam_date = exam_date
        self.chapters = chapters
        self.current_progress = current_progress

    @property
    def remaining_chapters(self):
        return max(0, self.chapters - self.current_progress)

    @property
    def days_until_exam(self):
        delta = self.exam_date - date.today()
        return max(0, delta.days)

    @property
    def completion_percentage(self):
        if self.chapters == 0:
            return 100.0
        return round((self.current_progress / self.chapters) * 100, 1)

    def __repr__(self):
        return (f"Subject(name='{self.name}', difficulty={self.difficulty}, "
                f"exam='{self.exam_date}', chapters={self.chapters}, "
                f"progress={self.current_progress})")


class StudentProfile:
    """Represents the student's availability and preferences."""

    def __init__(self, name, daily_study_hours, study_days_per_week=7,
                 preferred_session_length=1.5, break_between_subjects=0.25):
        """
        Args:
            name: Student's name
            daily_study_hours: Hours available for study per day
            study_days_per_week: Days per week available (default 7)
            preferred_session_length: Preferred length of each study session in hours
            break_between_subjects: Break time between different subjects in hours
        """
        self.name = name
        self.daily_study_hours = daily_study_hours
        self.study_days_per_week = min(7, max(1, study_days_per_week))
        self.preferred_session_length = preferred_session_length
        self.break_between_subjects = break_between_subjects
        self.subjects = []

    def add_subject(self, subject):
        self.subjects.append(subject)

    @property
    def total_weekly_hours(self):
        return self.daily_study_hours * self.study_days_per_week

    @property
    def sessions_per_day(self):
        """Maximum number of subject sessions that fit in a day."""
        session_with_break = self.preferred_session_length + self.break_between_subjects
        if session_with_break <= 0:
            return 1
        return max(1, int(self.daily_study_hours / session_with_break))

    def __repr__(self):
        return (f"StudentProfile(name='{self.name}', "
                f"hours/day={self.daily_study_hours}, "
                f"subjects={len(self.subjects)})")
