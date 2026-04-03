# AI Study Planner

A smart, personalized study planning tool designed for school students from **Class 6 to Class 12**. It creates balanced, stress-free study schedules that help students score well in exams.

![Study Planner](https://img.shields.io/badge/Class-6%20to%2012-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Platform](https://img.shields.io/badge/Platform-Web%20%7C%20Python-orange)

---

## Features

### Step-by-Step Setup
- Select your **class** (6th to 12th)
- Add **subjects** with topics, chapters, difficulty level
- Set **exam dates** for each subject
- Choose **daily study hours** and **preferred study time**

### Smart Scheduling
- **AI priority scoring** based on urgency, difficulty, workload, and progress
- **Even chapter distribution** across available days before each exam
- **Session-based timetable**: 25 min (Class 6-8), 35 min (Class 9-10), 45 min (Class 11-12)
- **10-minute breaks** between sessions to prevent burnout
- **Max 3-4 subjects per day** with a mix of easy and hard
- **Sunday = Weekly Revision + Self-Test day**

### Exam-Aware Planning
- Subjects **stop scheduling on exam day** (no study on the day of the exam)
- **Day before exam = Full Revision** of all topics for that subject
- **Exam day cards** with motivational messages
- Schedule **auto-calculates** from today until the last exam

### Study Resources
- **YouTube channel recommendations** per subject
- **Study techniques** tailored by class level
- **Revision tracker** with spaced repetition dates
- **Topic checklist** to track completed chapters

### Output Tabs
| Tab | Description |
|-----|-------------|
| Daily Timetable | Day-by-day sessions with breaks |
| Weekly Plan | Week-by-week table overview |
| Checklist | Checkboxes for every topic/chapter |
| Revision Tracker | Spaced revision dates per subject |
| Resources | YouTube channels, study tips |
| Tips | Personalized advice based on progress |

---

## How to Use

### Web Version (Recommended)
Just open `index.html` in any browser. No installation needed.

```
Double-click index.html
```

### Python CLI Version
```bash
python main.py
```
Choose option **2** for demo mode or **1** to set up your own profile.

---

## Project Structure

```
STUDY PLANNER/
├── index.html      # Web app (standalone, no server needed)
├── main.py         # Python CLI entry point
├── models.py       # Subject and StudentProfile data models
├── scheduler.py    # AI scheduling engine and priority scoring
├── display.py      # Terminal display and file export utilities
└── README.md
```

---

## Class-Level Study Approach

| Class | Focus Area |
|-------|-----------|
| 6-8 | Understanding concepts, reading chapters, making colorful short notes |
| 9-10 | Concept clarity, NCERT exercises, diagrams, sample papers |
| 11-12 | Deep understanding, numericals, PYQs, formula sheets, mock tests |

---

## Screenshots

**Step 1:** Enter your details and select your class

**Step 2:** Add subjects with topics (quick-add or manual)

**Step 3:** Set exam dates for each subject

**Step 4:** Get your personalized study plan with daily timetable, revision tracker, and more

---

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript (vanilla, no frameworks)
- **Backend**: Python 3 (optional CLI version)
- **Design**: Poppins font, gradient dark theme, responsive layout

---

## License

This project is open source and available under the [MIT License](LICENSE).

---

> "Small daily progress leads to big success. You can do this!"
