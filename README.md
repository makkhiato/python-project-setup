# Python Project Generator CLI

An automated command-line tool designed to instantly scaffold Python projects, manage virtual environments, install dependencies, initialize Git repositories, and launch Jupyter notebook or VS Code workflows.

---

## Features

- **Global Execution:** Run `setup [projectname]` from any directory in Windows Command Prompt.
- **Automated Virtual Environment:** Automatically creates a `.venv` virtual environment for every generated project.
- **Package Pre-installation:** Install required dependencies at creation time using `-p` or `--packages`.
- **Git & Remote Repository Integration:** Initialize Git, configure `.gitignore`, and optionally set up a remote repository with `-g` or `--git`.
- **Script vs. Notebook Workflows:** Generate standard Python scripts (`main.py`) or Jupyter Notebooks (`notebook.ipynb`) using `-j` or `--jupyter`. Automatically installs `ipykernel` and registers the environment kernel.
- **VS Code Integration:** Automatically open the new project directory in VS Code upon creation using `-v` or `--vscode`.

---

## Installation & PATH Setup

To run `setup` globally from any Command Prompt window, complete these one-time setup steps:

### 1. Configure `setup.bat`
Ensure the `setup.bat` file in your utility folder uses relative execution (`%~dp0`) so it runs correctly regardless of your working directory:

```cmd
@echo off
python "%~dp0setup_project.py" %*
```

### 2. Add to Windows PATH Variable

#### Option A: Via Command Prompt (Administrator)
```cmd
setx PATH "%PATH%;C:\path\to\your\PythonProjectSetup"
```

#### Option B: Via Windows Settings GUI
1. Press `Win + R`, type `sysdm.cpl`, and press **Enter**.
2. Go to **Advanced** > **Environment Variables**.
3. Under **User variables**, select `Path` and click **Edit**.
4. Click **New** and paste the folder path containing `setup.bat`.
5. Click **OK** on all dialogs and restart Command Prompt.

---

## Usage Syntax

```cmd
setup <project_name> [options]
```

### Command Arguments & Options

| Argument / Flag | Description |
| :--- | :--- |
| `project_name` | **Positional argument.** Name of the project folder to create. |
| `-p`, `--packages [PACKAGES ...]` | List of packages to install via `pip` inside the virtual environment. |
| `-v`, `--vscode` | Opens the created project directory in VS Code upon completion. |
| `-j`, `--jupyter` | Enables Jupyter setup: creates `notebook.ipynb`, installs `ipykernel`, and registers the project environment kernel. |
| `-g`, `--git [REPO_URL]` | Initializes a Git repository and `.gitignore`. Optionally accepts a remote URL. |
| `-h`, `--help` | Displays help information and exits. |

---

## Examples

**Standard project setup:**
Creates a project folder containing a `.venv` virtual environment and a blank `main.py`.
```cmd
setup my_script
```

**Create a project and pre-install packages:**
```cmd
setup data_tool -p pandas numpy matplotlib
```

**Initialize Git with a remote repository:**
```cmd
setup web_scraper -g https://github.com/username/web_scraper.git
```

**Create a Jupyter project and launch VS Code:**
Creates a `notebook.ipynb` file, installs `ipykernel`, registers the environment kernel, and opens the directory in VS Code.
```cmd
setup research_notes -j -v
```

**Full setup (Packages, Git Remote, Jupyter, and VS Code):**
```cmd
setup ml_experiment -j -v -p torch scikit-learn -g https://github.com/username/ml_experiment.git
```
