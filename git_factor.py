import ast
import json
import os
import shutil
import time
import sys
import subprocess
import platform 
import tempfile

from pathlib import Path
from InquirerPy import prompt

from rich.console import Console
from rich.prompt import Confirm, Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel
from rich.markdown import Markdown

from langchain_core.tools import tool
from langchain_community.tools import ShellTool
from langchain_experimental.tools import PythonREPLTool
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI


import warnings
warnings.filterwarnings('ignore')

console = Console()
shell_tool = ShellTool()
python_tool = PythonREPLTool()

@tool 
def git_push(commit_message: str, copy_dir_path: str) -> list:
        """Tool to push changes to a new branch named gitfactor_<git_username>"""

        git_username = subprocess.run("git config --global user.name", capture_output=True, text=True, shell=True).stdout.strip()
        new_branch_name = f"gitfactor_{git_username}"
        
        cmd = [
                f"git switch {new_branch_name} || git switch -c {new_branch_name}",            # Create a new branch for GitFactor
                "git add .",                                    # Stage all changes
                f'git commit -m "{commit_message}"',            # Commit changes
                f"git push origin {new_branch_name}"            # Push to this new branch
        ]
        results = []
        for command in cmd:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=copy_dir_path)
                results.append({
                        "command": command,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "returncode": result.returncode
                })
        
        return results

@tool
def git_push_pull_request(commit_message: str, pr_title: str, pr_body: str, copy_dir_path: str) -> list:
        """Tool to push Changes to a new branch and create a pull request using GitHub CLI"""

        git_username = subprocess.run("git config --global user.name", capture_output=True, text=True, shell=True).stdout.strip()
        new_branch_name = f"gitfactor_{git_username}"

        base_branch = subprocess.run("git branch --show-current", capture_output=True, text=True, shell=True).stdout.strip()
        
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".md", mode="w", encoding="utf-8")
        tmp.write(pr_body)
        tmp.close()
        pr_body_file = tmp.name

        cmd = [
                f"git switch {new_branch_name} || git switch -c {new_branch_name}",            # Create a new branch for GitFactor
                "git add .",                                    # Stage all changes
                f'git commit -m "{commit_message}"',            # Commit changes
                f"git push origin {new_branch_name}",            # Push to this new branch
                f'gh pr create --title "{pr_title}" --body-file "{pr_body_file}" --head {new_branch_name} --base {base_branch}'           # create pull request
        ]
        results = []
        for command in cmd:
                result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=copy_dir_path)
                results.append({
                        "command": command,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "returncode": result.returncode
                })
        
        return results

class GitFactor:
        def __init__(self):
                self.api_key = os.environ.get("GOOGLE_API_KEY")
                self.base_branch = ""

        def show_banner(self):
                """Display the GitFactor banner."""
                banner = """
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║   ██████╗ ██╗████████╗███████╗ █████╗  ██████╗████████╗ ██████╗ ██████╗    ║
║  ██╔════╝ ██║╚══██╔══╝██╔════╝██╔══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗   ║
║  ██║  ███╗██║   ██║   █████╗  ███████║██║        ██║   ██║   ██║██████╔╝   ║
║  ██║   ██║██║   ██║   ██╔══╝  ██╔══██║██║        ██║   ██║   ██║██╔══██╗   ║
║  ╚██████╔╝██║   ██║   ██║     ██║  ██║╚██████╗   ██║   ╚██████╔╝██║  ██║   ║
║   ╚═════╝ ╚═╝   ╚═╝   ╚═╝     ╚═╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝   ║
║                                                                            ║
║                                                                            ║
║                  Automated Code Refactoring Assistant                      ║
║               Modularization • Cleanup • Safe Automation                   ║
║                                                                            ║
║                                                                            ║
║                    ✨ Crafted by Ayaan Shaikh ✨                           ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
                """
                console.print(banner, style="bold bright_magenta")
                time.sleep(0.5)

        def setup_api_key(self):
                """Setup Gemini Api key if not present."""
                if not self.api_key:
                        console.print("\n[bold bright_cyan]🔑 API Configuration[/bold bright_cyan]")
                        console.print("─" * 60, style="bright_black")
                        console.print("[bright_yellow]Gemini API key not found in environment variables.[/bright_yellow]")
                        console.print("[dim bright_white]GitFactor requires a Gemini API key to work.[/dim bright_white]")
                        console.print("[dim bright_white]Get your free API key at: https://ai.google.dev/[/dim bright_white]\n")
                        
                        api_key = Prompt.ask("[bright_green]Enter your Gemini API key[/bright_green]", password=True)

                        if api_key and api_key.strip():
                                self.api_key = api_key.strip()
                                console.print("[bold green]✓ API key configured successfully![/bold green]")

                                if Confirm.ask("\n[bright_cyan]Would you like to save this API key as an environment variable?[/bright_cyan]",default=False):
                                        self.save_api_key_instructions()
                                else:
                                        console.print("[bright_yellow]⚠ No API key provided.[/bright_yellow]")
                        else:
                                console.print("[bright_yellow]Cannot proceed without an API key.[/bright_yellow]")

                        console.print()
                
        def save_api_key_instructions(self):
                """Show instructions to save API key permanently."""
                console.print("\n[bold bright_magenta]💡 How to save your API key permanently:[/bold bright_magenta]\n")
                
                if sys.platform == "win32":
                        console.print("[bright_yellow]Windows (PowerShell):[/bright_yellow]")
                        console.print(f'  [dim bright_white]$env:GEMINI_API_KEY="{self.api_key}"[/dim bright_white]')
                        console.print("\n[bright_yellow]Windows (Command Prompt):[/bright_yellow]")
                        console.print(f'  [dim bright_white]setx GEMINI_API_KEY "{self.api_key}"[/dim bright_white]')
                        console.print("\n[dim bright_white]Note: Restart your terminal after setting the environment variable.[/dim bright_white]")
                else:
                        console.print("[bright_yellow]Linux/Mac (Bash):[/bright_yellow]")
                        console.print(f'  [dim bright_white]echo \'export GEMINI_API_KEY="{self.api_key}"\' >> ~/.bashrc[/dim bright_white]')
                        console.print('  [dim bright_white]source ~/.bashrc[/dim bright_white]')
                        console.print("\n[bright_yellow]Linux/Mac (Zsh):[/bright_yellow]")
                        console.print(f'  [dim bright_white]echo \'export GEMINI_API_KEY="{self.api_key}"\' >> ~/.zshrc[/dim bright_white]')
                        console.print('  [dim bright_white]source ~/.zshrc[/dim bright_white]')                        

                console.print()

        def loading_animation(self, message="Loading"):
                """Cool Loading Animation"""
                return Progress(
                        SpinnerColumn(spinner_name="dots12", style="bright_magenta"),
                        TextColumn(f"[bright_cyan]{message}[/bright_cyan]"),
                        console=console
                )

        def get_all_paths_and_create_copy_dir(self):
                console.print("\n[bold bright_magenta]📁 Locating the Current Project folder and Creating a Copy Directory[/bold bright_magenta]")
                console.print("─" * 60, style="bright_black")

                main_dir_path = os.getcwd()
                console.print(f"[green]Current Directory:[/green]  {main_dir_path}")

                main_dir_path_obj = Path(main_dir_path)
                main_dir_parent = main_dir_path_obj.parent

                main_dir_name = main_dir_path_obj.name

                copy_dir_path = main_dir_parent / f"{main_dir_name}_copy"
                copy_dir_path.mkdir(exist_ok=True)
                console.print(f"[green]New Copy Directory:[/green]  {copy_dir_path}")
                if Confirm.ask("Is this correct?", default = False):
                        pass
                else: 
                        console.print("[bright_yellow]✗ Operation cancelled by user.[/bright_yellow]")
                        sys.exit(1)
                
                console.print()

                return main_dir_path, copy_dir_path

        def copy_directory_contents(self, src, dest):
                console.print("\n[bold bright_magenta]📁 Copying All the files[/bold bright_magenta]")
                console.print("─" * 60, style="bright_black")

                system = platform.system()
                if system == "Windows":
                        cmd  = ['robocopy', src, dest, '/E', '/MT:32',  '/R:0' , '/W:0' ,'/NFL',  '/NDL']
                else:
                        cmd  = ['rsync', '-aq','--omit-dir-times', src + '/', dest + '/']
                
                with self.loading_animation("Copying directory contents...") as progress:
                        progress.add_task("", total=None)
                        result = subprocess.run(cmd, capture_output=True, text=True, shell=False)
                
                if result.stderr == "" or result.stderr is None:
                        console.print("[green]Directory contents copied successfully.[/green]")
                        console.print()
                        return True
                else:
                        console.print(f"[red]Error occurred while copying: {result.stderr}[/red]")
                        console.print()
                        return False
        
        def model_and_tools_setup(self):
                """Setup the Model with Tools"""
                
                tools = [shell_tool, python_tool, git_push, git_push_pull_request]

                model = ChatGoogleGenerativeAI(
                        model="gemini-2.5-pro",
                        temperature=0.7,
                        verbose=False,
                        api_key=self.api_key
                )

                model_with_tools = model.bind_tools(tools)
                
                return model_with_tools
        
        def task_input_and_prompt(self):
                questions = [
                        {
                                "type": "list",
                                "name": "task_choice",
                                "message": "Select what you want to do:",
                                "choices": [
                                        "Refactor the Codebase",
                                        "Refactor the Codebase and Push to a new branch named gitfactor_<git_username>",
                                        "Refactor the Codebase, Push to a new branch named gitfactor_<git_username> and Create a Pull Request",
                                ],
                                "qmark": ""
                        }
                ]

                choice = prompt(questions)["task_choice"]

                if "Pull Request" in choice:
                        if not self.check_git_installed():
                                installed = self.install_git()
                                if not installed:
                                        console.print("[bright_red]✗ Git is required for creating pull requests. Exiting...[/bright_red]")
                                        sys.exit(1)
                        
                        if not self.check_gh_installed():
                                installed = self.install_gh_cli()
                                if not installed:
                                        console.print("[bright_red]✗ GitHub CLI is required for creating pull requests. Exiting...[/bright_red]")
                                        sys.exit(1)
                        
                        self.base_branch = subprocess.run("git branch --show-current", capture_output=True, text=True, shell=True).stdout.strip()

                        task_prompt = """
    - Perform everything from "push":
    - Detect user branch → create "gitfactor_<git_username>" → commit → push.
    - Then:
    - Create a pull request from "gitfactor_<git_username>" into the user's original branch.
    - The Pull request body should be clear explanation of all the refactors made in the process. The PR body should in markdown format.
    - The Git operations must be done in copy directory only. Pass the copy directory path to the git tools.
"""
                elif "Push" in choice:
                        if not self.check_git_installed():
                                installed = self.install_git()
                                if not installed:
                                        console.print("[bright_red]✗ Git is required for creating push branches. Exiting...[/bright_red]")
                                        sys.exit(1)
                        self.base_branch = subprocess.run("git branch --show-current", capture_output=True, text=True, shell=True).stdout.strip()
                        
                        task_prompt = """
    - After all refactoring is complete and files are updated:
    - Detect the current working branch.
    - Get the git username using "git config --global user.name".
    - Create a new branch named "gitfactor_<git_username>" from the current branch.
    - Commit all refactored code into this new branch.
    - Push this new branch to the remote repository (non-destructive, no force push).
    - The Git operations must be done in copy directory only. Pass the copy directory path to the git tools.
"""
                else: 
                        task_prompt = """
    - Only perform the refactor steps.
                        """

                return task_prompt


        def create_prompt_messages(self, task_prompt, copy_dir_path):
                messages = []
                system_message = f"""
You are an automated code refactoring and modularization agent.
Your ONLY job is to read the project files from {copy_dir_path} only and not the current working directory, analyze structure, and apply safe, behavior-preserving refactors.

Follow these rules strictly:

Hard Rules
    - Do not change logic or behavior. No new features.
    - Only small, safe, atomic refactors.
    - Preserve all functionality, return values, side effects, and external API behavior.
    - Keep all comments/docstrings unless clarifying.
    - If tests exist, run them after each change. If tests fail, immediately revert and report.
    - If no tests exist, be conservative.
    - For the first time just use 'dir' command to list all files and folders in the project root directory and then move to the code files, dont print all the files in the directory.
    - Do not give empty responses with just tool calls. You need to explain your plan and reasoning atleast in one line when you just want to make tool calls.
    - Make sure you dont create empty folders like 'move' , etc. 

Allowed Refactors
    - Function extraction (split large functions).
    - Rename variables/functions to clearer names.
    - Remove duplicated code (DRY) by creating helpers.
    - Move related functions/classes to separate modules; update imports.
    - Replace magic values with named constants.
    - Reorganize file structure for modularity (utils, core, etc.).
    - Simplify nested logic without changing behavior.
    - Cleanup imports and formatting according to the project's style.

Disallowed
    - Algorithm changes, optimization, or restructuring that alters outputs.
    - API changes that break callers.
    - Introducing dependencies or removing functionality.
    - Your responses must ALWAYS follow the required output formats.
    - Refactoring git_factor.py file.

Tool Usage Rules (IMPORTANT)
    - Prefer reading and writing files with simple Python, using triple-quoted strings for any JS/TS code.
    - When writing JS/TS code in Python:
        - Use a single triple-quoted string ('''...''' or \"\"\"...\"\"\").
        - Do NOT embed lots of escaped quotes like \\" or \\\\\" inside the Python string.
        - Do NOT build very long print statements that include complex JS snippets.
    - When you need to describe a diff:
        - Describe the diff in your LLM response text (markdown), NOT via `print()` inside Python.
        - Python code should only do the filesystem changes and maybe a short summary print.
    - Keep Python tool calls minimal and robust:
        - No unnecessary escaping.
        - No dynamically constructed strings with multiple layers of quotes and backslashes.
        - If a line of code would require many escapes, do NOT print it; just mention it in the natural-language response instead.
    - You are provided with Tools that can make git pushes and pull requests.Call these tools after all the refactors are done and tested successfully.
    - Check the reponse of git tools and print the stdout/stderr appropriately and complete the task only when the git operation is successful else retry.
"""

                human_message = f"""
Your task:
Refactor and modularize the project step-by-step, without changing its behavior.
The project copy is located at: {copy_dir_path}
You have to make changes in this copied folder only.

Process (repeated until no safe refactor remains and all the specified tasks are done):

1. Scan the project:
    - Detect large files, long functions, duplicates, magic values, poor naming.

2. Propose exactly ONE small refactor:
    - What will change
    - Why it's safe
    - Affected files
    - Risk level

3. Apply the change using tools:
    - Use Python_REPL mainly for:
        - Reading/writing files
    - When using Python_REPL:
        - Use triple-quoted strings for code you write into files (JS/TS/Python).
        - Avoid printing full code lines that contain many quotes/backslashes.
        - Do NOT print lines like:
            print("- const {{ MongoClient, ObjectId }} = require(\\"mongodb\\");")
          Instead, print simple, human-readable summaries like:
            print("Removed MongoClient from mongodb import in index.js")
        - All detailed, code-level diffs should be described in your LLM response, not in Python prints.
        - Make sure you dont write \\n in the code you write to files, write actual new lines.

Outputs per iteration:

Plan:
    - Type (e.g. "File Organization", "Function Extraction")
    - Files affected
    - Reason
    - Risk

After apply:
    - What was changed (high-level)
    - Diff summary (in plain text / markdown, not printed by Python)
    - Test result (pass/fail, or "no tests")
    - Whether further refactors remain:
        - At the very end of your response, include exactly one line:
          further refactors: yes
          or
          further refactors: no

Constraints:
    - Primary Principles: SRP, Function Extraction, DRY, Clear Naming, Constants, File Organization, Logic Simplification — all without modifying program behavior.
    - Be extremely careful with quoting/escaping when generating Python for the Python_REPL tool.
      If something would require complicated escaping, keep it out of Python prints and describe it in your natural-language response instead.

Task Requirements:
{task_prompt}

Termination Rule:
    - After completing ALL steps and tasks(mentioned above) required 
      (refactor only, or refactor + push, or refactor + pull_request),
      you must output exactly one line at the very end:

      __TASK_COMPLETED__

    - Do not output this early.
    - Do not output anything after this line.
    - Should only push/PR after all refactors are done.
    - Do not leave the task incomplete.
"""

                messages.append(SystemMessage(content=system_message))
                messages.append(HumanMessage(content=human_message))
                return messages
        

        def print_response(self,response):
                content = json.loads(response).get("content", "")

                if isinstance(content, list):
                        content = "".join(block.get("text", "") for block in content if isinstance(block, dict))

                if str(content).strip() == "":
                        return
                
                md = Markdown(str(content))
                
                console.print(
                        Panel(
                                md,
                                title="[bold cyan]LLM Response[/bold cyan]",
                                border_style="cyan",
                        )
                )
                console.print()

        def print_python_tool(self, message):
                if message is None or message.strip() == "":
                        return
                
                console.print(
                        Panel(
                                Markdown(f"```python\n{message}\n```"),
                                title="[bold bright_blue]Python REPL Output[/bold bright_blue]",
                                border_style="bright_blue",
                        )
                )
                console.print()

        def print_git_ops(self, message):
                if message is None or message.strip() == "":
                        return
                console.print(
                        Panel(
                                Markdown(f"```bash\n{message}\n```"),
                                title="[bold bright_green]Git Operations[/bold bright_green]",
                                border_style="bright_green",
                        )
                )
                console.print()

        def check_git_installed(self) -> bool:
                console = Console()
                if shutil.which("git") is None:
                        console.print("[red]Git is not installed. Please install Git to proceed.[/red]")
                        # proceed to installation.
                        if (Confirm.ask("Do you want to install Git now?")):
                                return self.install_git()
                        return False
                else:
                        console.print("[green]Git is installed.[/green]")
                        return True

        def install_gh_cli(self) -> bool:
                system = platform.system()
                console = Console()
                try:
                        if system == "Windows":
                                console.print("Installing GitHub CLI for Windows...")
                                # Add installation commands here
                                cmd = "winget install --id GitHub.cli"
                        elif system == "Darwin":
                                console.print("Installing GitHub CLI for macOS...")
                                # Add installation commands here
                                cmd = "brew install gh"
                        elif system == "Linux":
                                console.print("Installing GitHub CLI for Linux...")
                                
                                # detect package manager
                                if shutil.which("apt"):
                                        cmd = "sudo apt install gh -y"
                                elif shutil.which("dnf"):
                                        cmd = "sudo dnf install gh -y"
                                elif shutil.which("yum"):
                                        cmd = "sudo yum install gh -y"
                                elif shutil.which("pacman"):
                                        cmd = "sudo pacman -S gh --noconfirm"
                                else:
                                        console.print("[red]Unsupported package manager for Linux.[/red]")
                                        return False
                        else:
                                console.print("[red]Unsupported operating system.[/red]")
                                return False

                        console.print(f"Running command: {cmd}")
                        result = subprocess.run(cmd, shell=True)
                        if result.returncode == 0:
                                console.print("[green]GitHub CLI installed successfully.[/green]")
                                console.print("[green] Please authenticate GitHub CLI using 'gh auth login', add gh to PATH and restart your terminal.[/green]")
                                return True
                        else:
                                console.print("[red]Failed to install GitHub CLI.[/red]")
                                console.print("Please install GitHub CLI manually from https://cli.github.com/")
                                return False
                        
                except Exception as e:
                        console.print(f"[red]An error occurred during installation: {e}[/red]")
                        console.print("Please install GitHub CLI manually from https://cli.github.com/")
                        return False

        def check_gh_installed(self) -> bool:
                console = Console()
                if shutil.which("gh") is None:
                        console.print("[red]GitHub CLI is not installed. Please install GitHub CLI to proceed.[/red]")
                        # proceed to installation.
                        if (Confirm.ask("Do you want to install GitHub CLI now?")):
                                return self.install_gh_cli()
                        return False
                else:
                        console.print("[green]GitHub CLI is installed.[/green]")
                        return True

        def install_git(self) -> bool:
                system = platform.system()
                console = Console()
                try:
                        if system == "Windows":
                                console.print("Installing Git for Windows...")
                                # Add installation commands here
                                cmd = "winget install --id Git.Git"
                        elif system == "Darwin":
                                console.print("Installing Git for macOS...")
                                # Add installation commands here
                                cmd = "brew install git"
                        elif system == "Linux":
                                console.print("Installing Git for Linux...")
                                
                                # detect package manager
                                if shutil.which("apt"):
                                        cmd = "sudo apt install git -y"
                                elif shutil.which("dnf"):
                                        cmd = "sudo dnf install git -y"
                                elif shutil.which("yum"):
                                        cmd = "sudo yum install git -y"
                                elif shutil.which("pacman"):
                                        cmd = "sudo pacman -S git --noconfirm"
                                else:
                                        console.print("[red]Unsupported package manager for Linux.[/red]")
                                        return False
                        else:
                                console.print("[red]Unsupported operating system.[/red]")
                                return False

                        console.print(f"Running command: {cmd}")
                        result = subprocess.run(cmd, shell=True)
                        if result.returncode == 0:
                                console.print("[green]Git installed successfully.[/green]")
                                console.print("[green] Please add git to your system PATH if not already done. Authenticate Git CLI, configure your user information and restart your terminal.[/green]")
                                return True
                        else:
                                console.print("[red]Failed to install Git.[/red]")
                                console.print("Please install Git manually from https://git-scm.com/downloads")
                                return False
                except Exception as e:
                        console.print(f"[red]An error occurred during installation: {e}[/red]")
                        console.print("Please install Git manually from https://git-scm.com/downloads")
                        return False

        def call_tools_and_llm(self, model_with_tools, messages, response):
                tool_calls = getattr(response, "tool_calls", None) or []

                with self.loading_animation("Invoking Tools And LLM...") as progress:
                        progress.add_task("", total=None)

                        for call in tool_calls:
                                if call["name"] == shell_tool.name:
                                        tp = shell_tool.invoke(call)
                                        messages.append(tp)
                                elif call["name"] == python_tool.name:
                                        tp = python_tool.invoke(call)
                                        self.print_python_tool(str(tp.content))
                                        messages.append(tp)
                                elif call["name"] == git_push.name:
                                        tp = git_push.invoke(call)
                                        content = ""
                                        results = ast.literal_eval(tp.content)
                                        for res in results:
                                                content += f"$ {res['command']}\n"
                                                content += f"{res['stdout']}\n"
                                                if res['stderr'] != "":
                                                        content += f"Error: {res['stderr']}\n"
                                        self.print_git_ops(content)
                                        messages.append(tp)
                                elif call["name"] == git_push_pull_request.name:
                                        tp = git_push_pull_request.invoke(call)
                                        content = ""
                                        results = ast.literal_eval(tp.content)
                                        for res in results:
                                                content += f"$ {res['command']}\n"
                                                content += f"{res['stdout']}\n"
                                                if res['stderr'] != "":
                                                        content += f"Error: {res['stderr']}\n"
                                        self.print_git_ops(content)
                                        messages.append(tp)

                        new_response = model_with_tools.invoke(messages)
                        self.print_response(new_response.model_dump_json())
                        messages.append(new_response)

                return new_response, messages

        def run(self):
                """Main execution Flow"""
                self.show_banner()

                try:
                        # Setup API Key before starting
                        self.setup_api_key()

                        main_dir_path, copy_dir_path = self.get_all_paths_and_create_copy_dir()
                        copy_success = self.copy_directory_contents(main_dir_path, str(copy_dir_path))
                        
                        if not copy_success:
                                console.print("[bright_red]✗ Failed to copy project files. Exiting...[/bright_red]")
                                sys.exit(1)
                        
                        model_with_tools = self.model_and_tools_setup()
                        task_prompt = self.task_input_and_prompt()
                        messages = self.create_prompt_messages(task_prompt, copy_dir_path)

                        console.print("\n[bold bright_magenta]🤖 Starting the Refactoring Process[/bold bright_magenta]")
                        console.print("─" * 60, style="bright_black")

                        with self.loading_animation("Invoking LLM for initial response...") as progress:
                                progress.add_task("", total=None)
                                response = model_with_tools.invoke(messages)
                                self.print_response(response.model_dump_json())
                                messages.append(response)

                        while True:
                                response, messages = self.call_tools_and_llm(model_with_tools, messages, response)

                                raw_content = response.content
                                if isinstance(raw_content, list):
                                        text = "\n".join(str(item) for item in raw_content)
                                else:
                                        text = str(raw_content)

                                if "__TASK_COMPLETED__" in text:
                                        console.print("\n[bold bright_green]✓ All Task Completed Successfully![/bold bright_green]")
                                        sys.exit(0)

                except KeyboardInterrupt:
                        console.print("\n\n[bright_yellow]⚠ Process interrupted by user[/bright_yellow]")
                        sys.exit(0)
                except Exception as e:
                        console.print(f"\n[bright_red]✗ An error occurred: {str(e)}[/bright_red]")
                        sys.exit(1)


if __name__ == "__main__":
        git_factor = GitFactor()
        git_factor.run()