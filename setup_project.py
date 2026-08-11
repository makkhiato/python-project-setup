import argparse             # Module for parsing command-line flags and arguments
import json                 # Module for creating and writing valid JSON structure (used for blank .ipynb file)
import subprocess           # Module for executing system commands (e.g., pip, git, jupyter)
import sys                  # Module for interacting with the Python runtime and system (OS detection, python paths)
from pathlib import Path    # Object-oriented library for handling file system paths across OSs

class CustomArgumentParser(argparse.ArgumentParser):
    """
    Subclassing argparse.ArgumentParser allows overriding the default error handling. By default, argparse prints a long
    traceback. This custom class catches invalid flags or missing inputs and prints a clean user-friendly message instead.
    """
    def error(self, message):
        print(f"\n[X] ERROR: {message}")
        print("    Run 'setup --help' for usage instructions.\n")
        sys.exit(2)    # Exit code 2 is standard for CLI syntax errors

def run_cmd(cmd, cwd=None, error_msg=None, shell=False):
    """
    Helper function to run external terminal commands using subprocess.run safely.

    :param cmd: List of string arguments representing the command
    :param cwd: Directory in which to run the command (optional)
    :param error_msg: Custom message to display if the command fails (optional)
    :return: Command stdout as text if successful, or None if failed
    """
    try:
        # subprocess.run executes the command.
        # check=True raises a CalledProcessError if the command exits with an error code.
        # stdout/stderr=PIPE captures standard output and errors instead of printing raw logs.
        # text=True decodes output bytes directly into a Python string.
        res = subprocess.run(
            cmd,
            check=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=shell
        )
        return res.stdout

    except FileNotFoundError:
        # Triggered if the executable tool itself is not installed on the system
        print(f"[X] ERROR: Executable not found: '{cmd[0]}'. Make sure it is installed and added to PATH.")
        return None

    except subprocess.CalledProcessError as e:
        # Triggered if the command ran but failed
        err_details = e.stderr.strip() if e.stderr else str(e)
        msg = error_msg if error_msg else f"Failed command: {' '.join(cmd)}"
        print(f"[!] WARNING: {msg}\n    Details: {err_details}")
        return None

def main():
    # -------------------------------------------------------------------------
    # 1. COMMAND-LINE INTERFACE (CLI) CONFIGURATION
    # -------------------------------------------------------------------------
    parser = CustomArgumentParser(
        description="Automated Python project setup tool.",
        formatter_class=argparse.RawTextHelpFormatter
    )

    # Positional argument: Required first argument passed
    parser.add_argument(
        "project_name",
        help="Name of the project folder to create"
    )

    # Optional argument -p: Accepts zero or more values into a list via nargs="*"
    parser.add_argument(
        "-p", "--packages",
        nargs="*",
        default=[],
        help="List of packages to install"
    )

    # Optional argument -v: Open project in VS Code
    parser.add_argument(
        "-v", "--vscode",
        action="store_true",
        help="Open the created project directory in VS Code"
    )

    # Optional argument -j: Boolean flag. Returns True if passed, False if omitted
    parser.add_argument(
        "-j", "--jupyter",
        action="store_true",
        help="Enable jupyter setup"
    )

    # Optional argument -g: Flexible flag using nargs="?"
    #   - If -g is omitted completely -> default=False
    #   - If -g is passed without a URL -> const=True
    #   - If -g is passed with a URL -> captures the string URL
    parser.add_argument(
        "-g", "--git",
        nargs="?",
        const=True,
        default=False,
        metavar="REPO_URL",
        help="Initialize Git repository. Optionally pass a remote URL"
    )

    # Parse and validate incoming user inputs
    args = parser.parse_args()
    project_name = args.project_name

    # Path().resolve() converts relative paths into absolute paths on the file system
    project_dir = Path(project_name).resolve()

    print(f"\n=========================================")
    print(f" Setting up project: {project_name}")
    print(f"=========================================\n")

    # -------------------------------------------------------------------------
    # 2. DIRECTORY & VIRTUAL ENVIRONMENT CREATION
    # -------------------------------------------------------------------------
    print(f"[1/5] Creating directory and virtual environment...")
    try:
        # mkdir(parent=True, exist_ok=True) creates a folder safely without throwing an error if it exists
        project_dir.mkdir(parents=True, exist_ok=True)
        venv_dir = project_dir / ".venv"

        # sys.executable uses the active Python interpreter path to build the virtual environment
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    except Exception as e:
        print(f"[X] ERROR: Failed to create virtual environment: {e}")
        sys.exit(1)

    # Set system-dependent path structure for venv executables
    if sys.platform == "win32":
        venv_python = venv_dir / "Scripts" / "python.exe"
        venv_pip = venv_dir / "Scripts" / "pip.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
        venv_pip = venv_dir / "bin" / "pip"

    # Consolidate requested packages and remove duplicates using dict.fromkeys()
    packages = list(dict.fromkeys(args.packages))

    # If jupyter toggle (-j) is on, ensure ipykernel is added to the package install list
    if args.jupyter and "ipykernel" not in packages:
        packages.append("ipykernel")

    # -------------------------------------------------------------------------
    # 3. PACKAGE INSTALLATION & REQUIREMENTS GENERATION
    # -------------------------------------------------------------------------
    # Only install and generate requirements.txt if packages were specified or -j was toggled
    if packages:
        print(f"\n[2/5] Installing packages ({', '.join(packages)})...")
        run_cmd([str(venv_python), "-m", "pip", "install", "--upgrade", "pip", "--quiet"], error_msg="Failed to upgrade pip.")
        install_res = run_cmd([str(venv_pip), "install"] + packages, error_msg="Package installation failed")

        if install_res is not None:
            print(f"\n[3/5] Generating requirements.txt...")
            reqs = run_cmd([str(venv_pip), "freeze"], error_msg="Failed to run pip freeze.")
            if reqs is not None:
                (project_dir / "requirements.txt").write_text(reqs)
                print("    └─ Created requirements.txt")
        else:
            print("\n[3/5] Skipping requirements.txt (installation encountered errors).")
    else:
        # Skip pip operations if user requested no packages and didn't select Jupyter
        print("\n[2/5] No packages specified. Skipping pip install.")
        print("[3/5] Skipping requirements.txt generation (no packages installed).")

    # -------------------------------------------------------------------------
    # 4. STARTER TEMPLATE & JUPYTER CONFIGURATION
    # -------------------------------------------------------------------------
    print(f"\n[4/5] Configuring files and tools...")
    if args.jupyter:
        # Register virtual environment as a kernel with Jupyter using ipykernel
        kernel_res = run_cmd(
            [
                str(venv_python), "-m", "ipykernel", "install",
                "--user",
                f"--name={project_name}",
                f"--display-name=Python ({project_name})"
            ],
            error_msg="Failed to register Jupyter kernel."
        )
        if kernel_res is not None:
            print(f"    ├─ Registered Jupyter Kernel 'Python ({project_name})'")

        # Create a valid minimal blank Jupyter notebook JSON structure
        notebook_path = project_dir / "notebook.ipynb"
        if not notebook_path.exists():
            nb_content = {
                "cells": [],
                "metadata": {"language_info": {"name": "python"}},
                "nbformat": 4,
                "nbformat_minor": 2
            }
            # write_text automatically creates and opens the file, dumps the text, and closes it safely
            notebook_path.write_text(json.dumps(nb_content, indent=2))
            print("    └─ Created blank 'notebook.ipynb'")
    else:
        # Standard Mode: Create a blank main.py script
        main_path = project_dir / "main.py"
        if not main_path.exists():
            main_path.write_text("")
            print("    └─ Created blank 'main.py'")

    # -------------------------------------------------------------------------
    # 5. GIT & GITHUB AUTOMATION
    # -------------------------------------------------------------------------
    if args.git:
        print(f"\n[5/5] Initializing Git...")
        git_init = run_cmd(["git", "init"], cwd=project_dir, error_msg="Git is not installed or failed to initialize.")

        if git_init is not None:
            # Create standard .gitignore file excluding .venv and temporary cache files
            gitignore_content = (
                "# Virtual Environment\n.venv/\n\n"
                "# Python Cache\n__pycache__/\n*.py[cod]\n\n"
                "# Jupyter\n.ipynb_checkpoints/\n\n"
                "# Environment Variables\n.env\n"
            )
            (project_dir / ".gitignore").write_text(gitignore_content)
            print("    ├─ Created .gitignore")

            # Rename default branch from 'master' to 'main'
            run_cmd(["git", "branch", "-M", "main"], cwd=project_dir)

            # If a remote repository URL was passed, attach the remote origin
            if isinstance(args.git, str):
                repo_url = args.git
                remote_res = run_cmd(
                    ["git", "remote", "add", "origin", repo_url],
                    cwd=project_dir,
                    error_msg=f"Failed to add remote URL: {repo_url}"
                )
                if remote_res is not None:
                    print("    ├─ Set default branch to 'main'")
                    print(f"    └─ Linked remote origin to '{repo_url}'")
            else:
                print("    └─ Set default branch to 'main'")
    else:
        print("\n[5/5] Skipping Git setup.")

    print(f"\n✓ Setup complete! Project location:\n  {project_dir}\n")

    # -------------------------------------------------------------------------
    # 6. VS CODE AUTOMATION
    # -------------------------------------------------------------------------
    if args.vscode:
        print(f"\nOpening in VS Code...")
        run_cmd(
            ["code", str(project_dir)],
            error_msg="Failed to open VS Code. Ensure 'code' command is installed and added to PATH.",
            shell=(sys.platform == "win32")
        )


if __name__ == "__main__":
    main()