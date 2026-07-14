<div align="center">

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/CustomTkinter-GUI-5C6BC0?style=for-the-badge&logo=tkinter&logoColor=white"/>
<img src="https://img.shields.io/badge/Java-Grader-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white"/>
<img src="https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge&logo=windows&logoColor=white"/>
<img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>

<br/><br/>

# 🎓 OOP Grader

### Automated Grading & Plagiarism Detection for Java Student Submissions

*Built for Teaching Assistants — grade 100+ students in seconds, not hours.*

<br/>

![App Screenshot Placeholder](https://via.placeholder.com/900x500/1E1E1E/569CD6?text=OOP+Grader+%E2%80%94+Smart+Dashboard)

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

## 🖥️ Screenshots

<details>
<summary><b>📋 Dashboard — Previous Sessions</b></summary>
<br/>

The welcome screen lists all previous grading runs with date, folder, student count, compiled count, and average score. Click any row to reload that session.

```
Date              Folder          Total   Compiled   Avg Score
2026-06-02 22:00  Oop_mid_25      105     98         61.4%
2026-05-28 14:30  Oop_mid_25      105     95         58.2%
```

</details>

<details>
<summary><b>⚡ Grader View — Results Table</b></summary>
<br/>

Each student row shows:  
`# | Roll No | File | Compiled | Logic/100 | Exec/100 | Final | Grade | OPD✔ | InP✔ | Crit✔ | Status`

Click any row → the **Score Breakdown** panel opens below showing exactly which criteria passed/failed and **why**.

</details>

<details>
<summary><b>🔍 Plagiarism Tab</b></summary>
<br/>

After grading, click **Check Plagiarism** to run a pairwise similarity check across all student files. Results are sorted by similarity percentage:

| Risk | Threshold | Color |
|------|-----------|-------|
| 🔴 High | ≥ 80% | Red |
| 🟠 Medium | ≥ 60% | Orange |
| ⚫ Low | ≥ 30% | Grey |

Use the slider to adjust the minimum threshold and filter results.

</details>

---

## 🏗️ Project Architecture

```
oop_grader/
├── main.py                    # Entry point
├── requirements.txt           # Python dependencies
├── Build Windows App.bat      # One-click .exe builder
├── Run Grader.bat             # Quick launcher
│
└── app/
    ├── core/
    │   ├── analyzer.py        # Static OOP logic analysis (regex + AST patterns)
    │   ├── compiler.py        # javac compile + java runtime execution
    │   ├── grader.py          # Orchestrates all students (threaded worker)
    │   ├── plagiarism.py      # N-gram Jaccard similarity engine
    │   └── exporter.py        # CSV export
    │
    ├── gui/
    │   ├── main_window.py     # Main app window, navigation, result table
    │   ├── dashboard.py       # Session history welcome screen
    │   ├── detail_panel.py    # Per-student Score Breakdown + Source Code viewer
    │   ├── plagiarism_panel.py# Plagiarism results table (tk.Text-based, fast)
    │   └── widgets.py         # Reusable CTk widget components
    │
    └── utils/
        ├── config.py          # Colors, rubric, JDK detection
        ├── history.py         # Session persistence (~/.oop_grader/history.json)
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

### 📝 Grade Scale

| Grade | Score |
|-------|-------|
| A+ | ≥ 90 |
| A | ≥ 80 |
| B+ | ≥ 70 |
| B | ≥ 60 |
| C | ≥ 50 |
| D | ≥ 40 |
| F | < 40 |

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

To share with someone who doesn't have Python:

```bash
# Double-click this file OR run in terminal:
"Build Windows App.bat"
```

This will:
1. Auto-install PyInstaller
2. Package everything into `dist\OOP Grader\`
3. Open the output folder automatically

Share the entire `dist\OOP Grader\` folder (zip it first). Your friend just double-clicks `OOP Grader.exe` — no Python, no setup.

---

## 📁 Folder Structure for Student Files

The app expects student `.java` files in a flat folder:

```
Oop_mid_25/
├── 22BCE001_PatientBilling.java
├── 22BCE002_HospitalSystem.java
├── 22BCE003_Patient.java
├── ...
```

**Roll number extraction:** The app auto-detects roll numbers from filenames using patterns like `22BCE001`, `21CSE045`, etc.

---

## 🤝 Contributing

Feel free to open issues or PRs! Some ideas for future improvements:

- [ ] Support for multiple assignment rubrics
- [ ] JPlag integration for deeper plagiarism analysis
- [ ] Email/PDF report generation
- [ ] Dark/light theme toggle
- [ ] Batch export with individual student reports

---

## 👨‍💻 Author

**Swarup GL**  
GitHub: [@Swarupgl](https://github.com/Swarupgl)

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with ❤️ to save TAs from manual grading hell

⭐ **Star this repo if it saved you hours of work!** ⭐

</div>
