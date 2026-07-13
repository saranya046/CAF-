import os

# Centralized JSON storage paths
QUESTIONS_FILE = "questions.json"
CONTEXTS_FILE = "context.json"
ANSWERS_FILE = "answers.json"
INSTRUCTIONS_FILE = "instructions.json"
VERSIONS_FILE = "versions.json"
VARIANTS_FILE = "variants.json"
FEEDBACK_FILE = "feedback.json"
ITERATIONS_FILE = "iterations.json"

# Template file path
TEMPLATE_FILE = os.path.join("templates", "instruction_template.txt")

# Predefined feedback tags
FEEDBACK_TAGS = [
    "unclear",
    "verbose",
    "incomplete",
    "off-tone",
    "good structure",
    "needs more detail",
    "highly relevant",
    "persuasive"
]
