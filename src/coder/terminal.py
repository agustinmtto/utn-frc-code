"""Interfaz de terminal para el agente Python existente."""

from contextlib import redirect_stderr, redirect_stdout
from importlib.metadata import version
from io import StringIO
from pathlib import Path
import ast
import re
import sys
import time
import warnings

from rich import box
from rich.align import Align
from rich.console import Console, Group
from rich.markdown import Markdown
from rich.padding import Padding
from rich.panel import Panel
from rich.rule import Rule
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text
from coder.branding import ACCENT, WHITE, logo_art, title_art

MUTED = "#8997a6"
BORDER = "#577d92"
OUTPUT = Path("output/code_and_output.txt")


def display_width(console):
    return min(console.width, 108)


def show_welcome(console):
    width = display_width(console)
    wide = width >= 76
    compact = console.height < 27
    logo_width = min(30, max(21, round((width - 8) * .29))) if wide else min(22, max(8, width - 8))
    right_width = min(62, width - logo_width - 12) if wide else width - 8

    metadata = Text()
    metadata.append("Agente de Código Python\n", style=WHITE)
    metadata.append("Proyecto académico · Facultad Regional Córdoba\n\n", style=MUTED)
    for label, value in (
        ("Motor", f"CrewAI {version('crewai')}"),
        ("Modelo", "GPT-4o mini"),
        ("Entorno", "Docker · modo seguro"),
    ):
        metadata.append(f"{label:<11}", style=MUTED)
        metadata.append(value + ("\n" if label != "Entorno" else ""), style=WHITE)

    if right_width >= 25:
        wordmark, code = title_art(right_width, compact=compact)
        title = Group(wordmark, Text(), code, Text(), metadata)
    else:
        title = Group(Text("UTN FRC CODE", style=f"bold {ACCENT}"), metadata)

    logo = logo_art(logo_width, min(36 if compact else 44, round(logo_width * 1.5)))
    if wide:
        layout = Table.grid(padding=(0, 2), expand=False)
        layout.add_column(width=logo_width, no_wrap=True, vertical="middle")
        layout.add_column(width=right_width, vertical="middle")
        layout.add_row(logo, title)
        body = Align.center(layout)
    else:
        # Las ventanas estrechas usan el mismo pixel-art en formato vertical.
        body = Group(Align.center(logo), Text(), title)

    footer = Text("Presioná ", style=WHITE)
    footer.append("Enter", style=f"bold {ACCENT}")
    footer.append(" para continuar ", style=WHITE)
    footer.append("▌", style=ACCENT)
    contents = Group(Padding(body, (0, 1)), *([] if compact else [Text()]), Rule(style=BORDER), Text(), footer)
    console.print(Panel(contents, box=box.ROUNDED, border_style=BORDER,
                        padding=(0 if compact else 1, 2), width=width))


def show_session(console):
    header = Text("UTN FRC ", style="bold white")
    header.append("CODE", style=f"bold {ACCENT}")
    header.append("  ·  Python / Docker", style=MUTED)
    console.print(Panel(header, box=box.ROUNDED, border_style=BORDER,
                        width=display_width(console)))
    console.print(Text("  Escribí una consigna de Python para generar y ejecutar código.", style=WHITE))
    console.print(Text("  /help  comandos    /exit  salir", style=MUTED))


def show_help(console):
    commands = Table.grid(padding=(0, 3))
    commands.add_column(style=f"bold {ACCENT}")
    commands.add_column(style="white")
    for command, description in (
        ("/help", "Mostrar esta ayuda."),
        ("/clear", "Limpiar la pantalla."),
        ("/logs", "Ver mensajes de CrewAI de la última ejecución."),
        ("/exit", "Cerrar UTN FRC CODE."),
    ):
        commands.add_row(command, description)
    console.print(Panel(commands, title="Comandos", title_align="left",
                        border_style=BORDER, width=display_width(console)))


def ask(console):
    console.print()
    console.print(Rule(Text(" NUEVA CONSIGNA ", style=f"bold {ACCENT}"),
                       style=BORDER, align="left"), width=display_width(console))
    return console.input(Text("  > ", style=f"bold {ACCENT}")).strip()


def safe_text(message):
    return re.sub(r"\bsk-[A-Za-z0-9_-]+", "[clave oculta]", str(message))


def run_assignment(assignment):
    # Carga tardía: la pantalla inicial no necesita iniciar el agente.
    warnings.filterwarnings("ignore", category=SyntaxWarning, module=r"pysbd(?:\..*)?")
    from coder.crew import Coder

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    return Coder().crew().kickoff(inputs={"assignment": assignment}).raw


def result_body(raw):
    raw = str(raw)
    if re.search(r"^\s*```", raw, re.MULTILINE):
        return Markdown(raw, code_theme="monokai")

    # La tarea suele devolver código sin cercas Markdown, seguido de su salida.
    parts = re.split(r"(?im)^\s*#\s*salida(?:\s+del\s+c[oó]digo)?\s*:?\s*$", raw, maxsplit=1)
    code = parts[0].strip()
    try:
        if code:
            ast.parse(code)
            return Group(
                Syntax(code, "python", theme="monokai", background_color="default", word_wrap=True),
                *([Text("\nSalida", style=f"bold {ACCENT}"), Text(parts[1].strip())] if len(parts) > 1 else []),
            )
    except (SyntaxError, ValueError):
        pass
    return Text(raw)


def output_stamp():
    try:
        info = OUTPUT.stat()
        return info.st_mtime_ns, info.st_size
    except OSError:
        return None


def show_result(console, raw, elapsed, saved):
    console.print(Panel(result_body(raw), title=Text(" RESULTADO PYTHON ", style="bold green"),
                        title_align="left", border_style="green", box=box.ROUNDED,
                        padding=(1, 2), width=display_width(console)))
    console.print(Text(f"  Completado en {elapsed:.1f} s", style="green"))
    if saved:
        console.print(Text(f"  Archivo: {OUTPUT.as_posix()}", style=MUTED))


def run_terminal(executor=run_assignment, console=None):
    """Cada consigna desencadena una nueva ejecución del agente existente."""
    console = console or Console(file=sys.stdout, highlight=False)
    last_logs = ""
    if console.is_terminal:
        console.clear()
    show_welcome(console)
    if console.is_terminal and sys.stdin.isatty():
        try:
            console.input()
        except (EOFError, KeyboardInterrupt):
            console.print(Text("\n  Sesión finalizada. ¡Hasta luego!\n", style=ACCENT))
            return
        console.clear()
    show_session(console)

    while True:
        try:
            assignment = ask(console)
        except (EOFError, KeyboardInterrupt):
            break
        if not assignment:
            continue
        command = assignment.lower()
        if command in {"/exit", "/quit", "/salir"}:
            break
        if command == "/help":
            show_help(console)
            continue
        if command == "/clear":
            console.clear()
            show_session(console)
            continue
        if command == "/logs":
            console.print(Text.from_ansi(safe_text(last_logs)) if last_logs else Text("Todavía no hay registros de ejecución.", style=MUTED))
            continue
        if command.startswith("/"):
            console.print(Text("Comando desconocido. Escribí /help.", style="yellow"))
            continue

        logs = StringIO()
        before = output_stamp()
        started = time.monotonic()
        console.print(Text("  Ejecutando el agente Python…", style=ACCENT))
        try:
            with console.status("Generando y verificando código…", spinner="dots", spinner_style=ACCENT):
                with redirect_stdout(logs), redirect_stderr(logs):
                    raw = executor(assignment)
            after = output_stamp()
            show_result(console, raw, time.monotonic() - started, after is not None and after != before)
        except KeyboardInterrupt:
            console.print(Text("  Ejecución interrumpida.", style="yellow"))
        except Exception as error:
            console.print(Panel(Text(safe_text(f"{type(error).__name__}: {error}")),
                                title="No se completó la consigna", border_style="red",
                                width=display_width(console)))
            console.print(Text("  Usá /logs para revisar los detalles o intentá otra consigna.", style=MUTED))
        finally:
            last_logs = logs.getvalue()
            logs.close()

    console.print(Text("\n  Sesión finalizada. ¡Hasta luego!\n", style=ACCENT))
