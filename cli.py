import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
from rich import box

from core.engine import LightningEngine
from core.executor import SafeExecutor

console = Console()

RISK_COLORS = {
    "safe":      "bright_green",
    "moderate":  "yellow",
    "dangerous": "bright_red",
}

RISK_ICONS = {
    "safe":      "✅",
    "moderate":  "⚠️ ",
    "dangerous": "🚨",
}


def print_banner():
    """Print the Lightning logo at startup."""
    console.print(Panel(
        "[bold yellow]\n  ⚡ LIGHTNING\n[/bold yellow]"
        "[dim]  AI-powered Linux assistant\n[/dim]",
        border_style="yellow",
        padding=(0, 4)
    ))


def print_command_card(command, explanation, risk, requires_sudo):
    """
    Print a beautiful card showing the generated command.
    Uses a Rich Table for clean alignment.
    """
    risk_color = RISK_COLORS.get(risk, "white")
    risk_icon  = RISK_ICONS.get(risk, "•")

    
    syntax = Syntax(command, "bash", theme="monokai",
                    background_color="default")

    table = Table.grid(padding=(0, 1))
    table.add_column(style="dim", width=14)
    table.add_column()

    table.add_row("Command",     syntax)
    table.add_row("Explanation", Text(explanation, style="white"))
    table.add_row("Risk",        Text(f"{risk_icon} {risk.upper()}",
                                      style=risk_color))
    table.add_row("Sudo needed", Text("Yes" if requires_sudo else "No",
                                      style="cyan"))

    console.print(Panel(
        table,
        title="[bold]⚡ Command Ready[/bold]",
        border_style=risk_color,
        padding=(1, 2)
    ))


def print_output(output, success, blocked=False):
    """Print the result of running a command."""
    if blocked:
        console.print(Panel(
            Text("🚫 " + output, style="bold red"),
            title="[red]Blocked[/red]",
            border_style="red"
        ))
        return

    title = "[green]✅ Output[/green]" if success else "[red]❌ Failed[/red]"
    style = "green" if success else "red"
    body  = output if output else "[dim](no output)[/dim]"

    console.print(Panel(body, title=title,
                        border_style=style, padding=(1, 2)))


# ── CLI entry point ────────────────────────────────────────────────────────
# @click.group means this script can have multiple sub-commands
# like: python3 cli.py interactive
#       python3 cli.py run "show disk usage"

@click.group(invoke_without_command=True)
@click.pass_context
@click.option("--dry-run", is_flag=True,
              help="Show commands without executing them.")
@click.option("--auto", is_flag=True,
              help="Auto-run safe commands without asking.")
def cli(ctx, dry_run, auto):
    """⚡ Lightning — Natural language to Linux commands."""
    ctx.ensure_object(dict)
    ctx.obj["dry_run"] = dry_run
    ctx.obj["auto"]    = auto

    # If no sub-command given, start interactive mode
    if ctx.invoked_subcommand is None:
        ctx.invoke(interactive, dry_run=dry_run, auto=auto)


@cli.command()
@click.option("--dry-run", is_flag=True)
@click.option("--auto",    is_flag=True)
def interactive(dry_run, auto):
    """Start the interactive Lightning shell."""
    print_banner()

    if dry_run:
        console.print("[yellow]🔒 DRY RUN — commands will not execute[/yellow]\n")
    if auto:
        console.print("[cyan]⚡ AUTO MODE — safe commands run automatically[/cyan]\n")

    engine   = LightningEngine()
    executor = SafeExecutor(dry_run=dry_run)

    console.print("[dim]Type anything in plain English.[/dim]")
    console.print("[dim]Commands: 'quit' to exit | 'clear' to reset memory[/dim]\n")

    # ── Main loop ──
    while True:
        try:
            user_input = Prompt.ask("[bold yellow]⚡[/bold yellow]")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye! ⚡[/dim]")
            break

        if not user_input.strip():
            continue

        # Built-in commands
        if user_input.lower() in ("quit", "exit", "q"):
            console.print("[dim]Goodbye! ⚡[/dim]")
            break

        if user_input.lower() == "clear":
            engine.clear_history()
            console.print("[dim]Memory cleared.[/dim]\n")
            continue

        # ── Translate ──
        with console.status("[yellow]Thinking...[/yellow]", spinner="dots"):
            try:
                result = engine.translate(user_input)
            except Exception as e:
                console.print(f"[red]Translation error: {e}[/red]\n")
                continue

        print_command_card(
            result.command,
            result.explanation,
            result.risk,
            result.requires_sudo
        )

        # ── Decide whether to run ──
        should_run = False

        if dry_run:
            # Executor handles dry run internally
            should_run = True

        elif auto and result.risk == "safe":
            # Auto mode only runs safe commands automatically
            console.print("[dim]Auto-running (safe command)...[/dim]")
            should_run = True

        elif result.risk == "dangerous":
            # Always ask explicitly for dangerous commands
            console.print("[bold red]⚠️  This is a DANGEROUS command![/bold red]")
            should_run = Confirm.ask("[red]Are you sure?[/red]", default=False)

        else:
            # Normal — just ask yes/no
            should_run = Confirm.ask("Run this command?", default=True)

        # ── Execute ──
        if should_run:
            with console.status("[yellow]Running...[/yellow]", spinner="dots"):
                exec_result = executor.run(result.command)

            print_output(
                exec_result.block_reason if exec_result.blocked
                else exec_result.output,
                exec_result.success,
                exec_result.blocked
            )

        console.print()


@cli.command()
@click.argument("prompt", nargs=-1, required=True)
@click.option("--execute", "-e", is_flag=True,
              help="Execute after translating.")
@click.option("--dry-run", is_flag=True)
def run(prompt, execute, dry_run):
    """Translate a single command and optionally run it.

    Example: python3 cli.py run "show disk usage" --execute
    """
    text     = " ".join(prompt)
    engine   = LightningEngine()
    executor = SafeExecutor(dry_run=dry_run)

    with console.status("[yellow]Thinking...[/yellow]", spinner="dots"):
        try:
            result = engine.translate(text)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return

    print_command_card(result.command, result.explanation,
                       result.risk, result.requires_sudo)

    if execute or dry_run:
        exec_result = executor.run(result.command)
        print_output(
            exec_result.block_reason if exec_result.blocked
            else exec_result.output,
            exec_result.success,
            exec_result.blocked
        )
if __name__ == "__main__":
    cli()
