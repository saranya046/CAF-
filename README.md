# Restaurant Context Assembly Framework (Restaurant CAF)

The Restaurant Context Assembly Framework (CAF) is a deterministic context engineering and prompt management tool. It collects restaurant characteristics, compiles normalized context structures, and generates campaign prompt instructions through customizable layouts and rigorous version controls.

---

## Architecture
The framework follows a clean, layered architecture separating the Streamlit UI, business logic, storage access, and templates.

```mermaid
graph TD
    UI[app.py Streamlit Frontend] --> QE[question_engine.py]
    UI --> CB[context_builder.py]
    UI --> IB[instruction_builder.py]
    UI --> VC[version_control.py]
    UI --> VG[variant_generator.py]
    UI --> FB[feedback.py]
    UI --> IT[iteration.py]
    
    QE & CB & IB & VC & VG & FB & IT --> Storage[storage.py Abstraction Layer]
    Storage --> JSON[JSON Local Storage Database]
```

1. **Presentation Layer (`app.py`)**: Renders a sidebar-based dashboard, interactive forms, logic editors, diff viewers, and evaluation tabs.
2. **Logic Layer (`modules/`)**: Individual engines for questionnaires, substitutions, version histories, variant generation, feedback logging, and iteration audits.
3. **Model Layer (`modules/models.py`)**: Dataclasses enforcing structured schemas and data contracts.
4. **Storage Layer (`modules/storage.py`)**: Unified JSON CRUD operations for all entities, maintaining relational integrity.
5. **Template Layer (`templates/`)**: Houses the parameterizable text templates used for compiling instructions.

---

## Folder Structure
```
Restaurant_CAF/
├── app.py                      # Main Streamlit UI dashboard and navigation controller
├── database.py                 # local database storage and directory initializer
├── config.py                   # Global static configurations, feedback tags, and paths
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── questions.json              # Definitions of form questions and conditional logic
├── templates/
│   └── instruction_template.txt  # Core prompt assembly template with bracket placeholders
└── modules/
    ├── __init__.py             # Package marker
    ├── question_engine.py      # Module 1: Form widgets rendering & input validation
    ├── context_builder.py      # Module 2: Maps raw answers to normalized Context configuration
    ├── instruction_builder.py  # Module 3: Substitutes placeholders in templates
    ├── version_control.py      # Module 4: Saves, diffs, and rolls back instruction history
    ├── variant_generator.py    # Module 5: Rearranges layouts into alternate variants
    ├── feedback.py             # Module 6: Registers evaluations, rating scores, and tags
    ├── iteration.py            # Module 7: Crawls ancestry links to trace context lineages
    ├── storage.py              # Central local JSON file CRUD actions
    ├── utils.py                # Formatting and diff utilities
    └── models.py               # Strongly-typed Dataclass entities
```

---

## Installation
1. Ensure Python 3.9+ is installed.
2. Open a terminal in the project directory:
   ```bash
   cd Restaurant_CAF
   ```
3. Install dependencies using pip:
   ```bash
   pip install -r requirements.txt
   ```

---

## Database Setup & Initialization
Since the framework is configured to use **JSON Local Storage**, no external database servers or SQLite setups are required. 
Upon booting the application, `database.init_db()` is invoked. This automatically creates:
* The `templates/` folder (if missing)
* Empty list containers in `context.json`, `instructions.json`, `versions.json`, `variants.json`, `feedback.json`, and `iterations.json`.
* An empty map object `{}` in `answers.json`.
* Seeding for questions in `questions.json`.

If you ever wish to purge or reset the databases to their default empty states, simply delete the generated JSON files (excluding `questions.json` and the `templates/` folder).

---

## Run Instructions
Launch the Streamlit interface locally:
```bash
streamlit run app.py
```
This will start a local server and print the address (typically `http://localhost:8501`) in your browser.

---

## Future Scope
1. **Direct API Integration**: Export the completed prompt instruction text directly to model endpoints (e.g., Gemini API, Vertex AI) for automated execution.
2. **Template Library Manager**: Support creating, editing, and switching between multiple custom instruction templates from within the Streamlit UI.
3. **Advanced Telemetry Analytics**: Render graphical analytics on feedback tags and rating distributions over time using Streamlit's native charting (e.g., `st.line_chart` or `st.bar_chart`).
4. **Multi-User Collaboration**: Transition from single-user JSON files to relational cloud storage (PostgreSQL/SQL Server) for enterprise teams.
