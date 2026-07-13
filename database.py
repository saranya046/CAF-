import os
import json
import config

def init_db(force: bool = False) -> None:
    """
    Initializes local JSON database files with their base structures if they do not exist.
    If force is True, files will be reset.
    """
    # Create templates directory if not exists
    os.makedirs(os.path.dirname(config.TEMPLATE_FILE), exist_ok=True)

    # List of files to initialize as list []
    list_files = [
        config.CONTEXTS_FILE,
        config.INSTRUCTIONS_FILE,
        config.VERSIONS_FILE,
        config.VARIANTS_FILE,
        config.FEEDBACK_FILE,
        config.ITERATIONS_FILE
    ]

    for filepath in list_files:
        if force or not os.path.exists(filepath):
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump([], f, indent=4, ensure_ascii=False)

    # Initialize answers.json as dictionary {}
    if force or not os.path.exists(config.ANSWERS_FILE):
        with open(config.ANSWERS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4, ensure_ascii=False)

    # Initialize questions.json only if it doesn't exist
    if not os.path.exists(config.QUESTIONS_FILE):
        with open(config.QUESTIONS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4, ensure_ascii=False)
