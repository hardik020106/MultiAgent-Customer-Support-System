from pathlib import Path

ROOT = Path.cwd()

DIRECTORIES = [
    "app",
    "app/agents",
    "app/services",
    "app/static",
    "app/templates",
    "data",
    "rails",
]

FILES = [
    ".env",
    "app/agents/workflow.py",
    "app/config.py",
    "app/db.py",
    "app/main.py",
    "app/services/aws_client.py",
    "app/services/facts.py",
    "app/services/guardrails.py",
    "app/services/llm.py",
    "app/services/memory.py",
    "app/static/app.js",
    "app/static/style.css",
    "app/templates/index.html",
    "app/__init__.py",
    "data/orders.json",
    "data/policies.json",
    "rails/config.yml",
    "rails/rails.co",
]

def main():
    created_dirs = 0
    created_files = 0
    existing_files = 0

    for directory in DIRECTORIES:
        dir_path = ROOT / directory
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            created_dirs += 1
        print(f"Directory already exists: {dir_path}")

    for file in FILES:
        file_path = ROOT / file
        file_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure parent directories exist
        if not file_path.exists():
            file_path.touch(exist_ok=True)
            created_files += 1
        else:
            existing_files += 1
        print(f"Created file: {file_path}")

    print(f"Total directories created: {created_dirs}")
    print(f"Total files created: {created_files}")
    print(f"Total existing files: {existing_files}")

if __name__ == "__main__":
    main()