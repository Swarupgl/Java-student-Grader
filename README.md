<div align="center">

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/CustomTkinter-GUI-5C6BC0?style=for-the-badge&logo=tkinter&logoColor=white"/>
<img src="https://img.shields.io/badge/Java-Grader-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white"/>
<img src="https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge&logo=windows&logoColor=white"/>
<img src="https://img.shields.io/badge/Copyright-%C2%A9%202026%20Swarup%20GL-red?style=for-the-badge"/>

<br/><br/>

# 🎓 OOP Grader

### Automated Grading & Plagiarism Detection for Java Student Submissions

*Built for Teaching Assistants — grade 100+ students in seconds, not hours.*

**© 2026 Swarup GL — All Rights Reserved**

</div>

---

## ✨ What is OOP Grader?

**OOP Grader** is a Windows desktop application that automates the evaluation of student Java programming assignments — specifically the *Hospital Patient Billing System* OOP problem. It combines **static code analysis** (logic scoring) with **runtime execution testing** (output scoring) to give every student a fair, consistent, and detailed grade.

No more manually reading 100 Java files. No more copy-paste grading. Just point it at a folder and click **Run**.

---

## 🚀 Key Features

| Feature | Description |
|---------|-------------|
| 🧠 **Logic Scoring** | Static analysis of OOP concepts — inheritance, encapsulation, correct method formulas |
| ⚙️ **Execution Scoring** | Compiles & runs each file, checks output against expected billing values |
| 🔍 **Plagiarism Detection** | Offline n-gram similarity engine — catches copy-paste even with renamed variables |
| 📋 **Session Dashboard** | View all past grading sessions with date, averages, and quick CSV access |
| 📊 **Export to CSV** | One-click export of all results with per-category scores |
| 🪟 **Resizable UI** | Draggable split panels, full maximize/minimize support |
| 📦 **Standalone .exe** | Package into a Windows app — no Python needed on friend's machine |

---

## 🏗️ Project Architecture

```
oop_grader/
├── main.py                    # Entry point (includes copyright verification)
├── requirements.txt           # Python dependencies
├── Build Windows App.bat      # One-click .exe builder
├── Run Grader.bat             # Quick launcher
│
└── app/
    ├── core/
    │   ├── analyzer.py        # Static OOP logic analysis
    │   ├── compiler.py        # javac compile + java runtime execution
    │   ├── grader.py          # Orchestrates all students (threaded worker)
    │   ├── plagiarism.py      # N-gram Jaccard similarity engine
    │   └── exporter.py        # CSV export
    │
    ├── gui/
    │   ├── main_window.py     # Main app window, navigation, result table
    │   ├── dashboard.py       # Session history welcome screen
    │   ├── detail_panel.py    # Per-student Score Breakdown + Source Code viewer
    │   ├── plagiarism_panel.py# Plagiarism results table
    │   └── widgets.py         # Reusable CTk widget components
    │
    └── utils/
        ├── config.py          # Colors, rubric, JDK detection
        ├── history.py         # Session persistence
        ├── copyright.py       # Embedded copyright & tamper detection
        └── logger.py          # Thread-safe console logger
```

---

## ⚙️ Grading Rubric

### 🧠 Logic Score (100 pts) — Static Analysis

| Category | Points | What it checks |
|----------|--------|----------------|
| **Class Hierarchy** | /30 | `Patient` base class, `OPDPatient`, `InPatient`, `CriticalPatient` subclasses, `extends` keyword |
| **Data Members** | /20 | Correct fields — `roomCharge`, `medicineCharges`, `nursingCharges`, `surgeryCharges`, etc. |
| **Methods & Formulae** | /35 | `calculateBill()` with correct billing formulas (OPD=500, InP=5000, Critical=10500) |
| **OOP Concepts** | /15 | `@Override`, polymorphism, constructors, `super()` usage |

### ⚙️ Execution Score (100 pts) — Runtime Testing

| Check | Points |
|-------|--------|
| Compiles without errors | 40 |
| OPD bill output = 500 | 20 |
| InPatient bill output = 5000 | 20 |
| Critical bill output = 10500 | 20 |

### 🎯 Final Score

$$\text{Final} = (\text{Logic} \times w_L) + (\text{Execution} \times w_E)$$

Default weights: **Logic 50% + Execution 50%** — adjustable via sliders in the UI.

---

## 🔬 Plagiarism Detection Algorithm

The plagiarism engine is **fully offline** — no external tools needed.

```
1. NORMALIZE each Java file
   ├── Remove comments (// and /* */)
   ├── Replace string/number literals with tokens
   └── Strip whitespace variations

2. TOKENIZE
   ├── Keep Java keywords (class, extends, if, return, void...)
   └── Replace all identifiers (variable/method names) → _ID_
       ← This catches renaming tricks!

3. N-GRAM SIMILARITY (n=6)
   └── Jaccard(A, B) = |shared 6-grams| / |total 6-grams|

4. REPORT all pairs above threshold, sorted by similarity
```

**For 105 students → 4,950 pairs compared in ~3 seconds.**

---

## 🛠️ Installation & Running

### Prerequisites
- Python 3.10+
- JDK 8+ (for execution scoring) — add `javac` to PATH

### Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/Swarupgl/Java-student-Grader.git
cd Java-student-Grader

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python main.py
```

Or just **double-click `Run Grader.bat`**.

### Dependencies

```
customtkinter>=5.2.0
Pillow>=10.0.0
```

---

## 📦 Building a Standalone Windows .exe

```bash
# Double-click this file OR run in terminal:
"Build Windows App.bat"
```

Share the entire `dist\OOP Grader\` folder (zip it first).

---

## 👨‍💻 Author

**Swarup GL**  
GitHub: [@Swarupgl](https://github.com/Swarupgl)

---

## ⚖️ Copyright & Legal Notice

```
Copyright © 2026 Swarup GL. All Rights Reserved.

This software and its source code are the exclusive intellectual
property of Swarup GL.

Unauthorised copying, redistribution, modification, sublicensing
or commercial use of this software, via any medium, is strictly
prohibited without the express written permission of the author.

The copyright notice embedded in this application may not be
removed, altered, or obscured by any means.

Contact: https://github.com/Swarupgl
```

> ⚠️ This project is **NOT open source**. Cloning this repository is permitted for **personal, non-commercial reference only**. Any reproduction, redistribution, or derivative works without written permission from the author is a violation of copyright law.

---

<div align="center">

Made with ❤️ by **Swarup GL**

**© 2026 Swarup GL — All Rights Reserved**

</div>
