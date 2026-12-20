#!/usr/bin/env python3
"""Add custom desktop actions to Xfce on Trixie64 XFCE_FUSILLI."""
import argparse
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from xml.dom import Node, minidom
from xml.parsers.expat import ExpatError

HOME_DIR = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME_DIR / ".config")
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME_DIR / ".local/share")
ACTIONS = CONFIG / "Thunar/uca.xml"
DIRECTORIES = CONFIG / "user-dirs.dirs"
INSTALL_DIR = DATA / "pp4mnk-desktop-menu"
HELPER = INSTALL_DIR / "PP4MNK-Menu-Escritorio.py"
PREFIX = "pp4mnk-desktop-menu-"
TOOLS = "Herramientas PP4MNK"
TEMPLATES = {
    "Script Bash.sh": "#!/usr/bin/env bash\n",
    "Script Python.py": "#!/usr/bin/env python3\n",
    "README.md": "# Nombre del proyecto\n\n",
}


def atomic_write(path, content, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(content)
            output.close()
            temporary.chmod(mode)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def backup(path):
    if path.is_file():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        copy = INSTALL_DIR / f"{path.name}.{stamp}.bak"
        shutil.copy2(path, copy)
        print(f"Copia de seguridad: {copy}")


def user_dir(key, default=None):
    if DIRECTORIES.is_file():
        for line in DIRECTORIES.read_text(encoding="utf-8").splitlines():
            match = re.match(rf"^\s*XDG_{key}_DIR\s*=\s*(.*)$", line)
            if match:
                parts = shlex.split(match[1], comments=True)
                if len(parts) == 1:
                    value = re.sub(r"^\$(?:HOME\b|\{HOME\})",
                                   lambda _: str(HOME_DIR), parts[0])
                    path = Path(value)
                    return path if path.is_absolute() else default
    return default


def install_templates():
    directory = user_dir("TEMPLATES")
    if directory is None or directory.resolve() == HOME_DIR.resolve():
        directory = HOME_DIR / "Templates"
        previous = DIRECTORIES.read_text(encoding="utf-8") if DIRECTORIES.exists() else ""
        lines = [line for line in previous.splitlines()
                 if not re.match(r"^\s*XDG_TEMPLATES_DIR\s*=", line)]
        lines.append('XDG_TEMPLATES_DIR="$HOME/Templates"')
        directory.mkdir(parents=True, exist_ok=True)
        backup(DIRECTORIES)
        atomic_write(DIRECTORIES, ("\n".join(lines) + "\n").encode())
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in TEMPLATES.items():
        try:
            with (directory / name).open("x", encoding="utf-8") as template:
                template.write(content)
        except FileExistsError:
            pass


def read_actions():
    if ACTIONS.exists():
        return minidom.parse(str(ACTIONS))
    for base in (os.environ.get("XDG_CONFIG_DIRS") or "/etc/xdg").split(":"):
        defaults = Path(base) / "Thunar/uca.xml"
        if defaults.is_file():
            return minidom.parse(str(defaults))
    return minidom.parseString("<actions/>")


def field(action, tag):
    for child in action.childNodes:
        if child.nodeType == Node.ELEMENT_NODE and child.tagName == tag:
            if child.firstChild and child.firstChild.nodeType == Node.TEXT_NODE:
                return child.firstChild.data.strip()
    return ""


def action_node(document, key, label, icon, submenu, pattern):
    node = document.createElement("action")
    command = f"{shlex.quote(sys.executable)} {shlex.quote(str(HELPER))} --action {key}"
    for tag, value in (
        ("icon", icon), ("name", label), ("submenu", submenu),
        ("unique-id", PREFIX + key), ("command", command.replace("%", "%%")),
        ("description", label), ("patterns", pattern), ("directories", ""),
    ):
        element = document.createElement(tag)
        if value:
            element.appendChild(document.createTextNode(value))
        node.appendChild(element)
    return node


def save_available():
    try:
        state = Path("/etc/rc.d/PUPSTATE").read_text(encoding="utf-8")
    except FileNotFoundError:
        return False
    return bool(shutil.which("save2flash") and re.search(
        r"(?m)^\s*PUPMODE\s*=\s*['\"]?13['\"]?\s*(?:#.*)?$", state))


def refresh():
    if os.environ.get("DISPLAY") and shutil.which("xfdesktop"):
        subprocess.run(["xfdesktop", "--reload"], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def configure(remove=False):
    if remove and not ACTIONS.exists():
        return
    document = read_actions()
    root = document.documentElement
    if root.tagName != "actions":
        raise ValueError(f"El formato de {ACTIONS} no es el esperado.")
    for action in list(root.getElementsByTagName("action")):
        if field(action, "unique-id").startswith(PREFIX):
            root.removeChild(action)

    if not remove:
        # Xfdesktop passes the desktop folder to the same provider as Thunar.
        desktop = user_dir("DESKTOP", HOME_DIR / "Desktop")
        pattern = desktop.name or "*"
        capture = action_node(document, "capture", "Capturar área…",
                              "applets-screenshooter", "", pattern)
        terminal = next((action for action in root.getElementsByTagName("action")
                         if "TerminalEmulator" in field(action, "command")
                         or field(action, "name") == "Open Terminal Here"), None)
        root.insertBefore(capture, terminal.nextSibling if terminal else None)
        keyboard = TOOLS + "/Teclado"
        items = [
            ("es", "Español", "input-keyboard", keyboard),
            ("us", "English (US)", "input-keyboard", keyboard),
            ("gb", "English (UK)", "input-keyboard", keyboard),
            ("fusilli", "Configurar Fusilli…", "preferences-desktop", TOOLS),
            ("monitor", "Monitor del sistema", "utilities-system-monitor", TOOLS),
            ("ssd", "PP4MNK SSD Care", "drive-harddisk", TOOLS),
        ]
        if save_available():
            items.append(("save", "Guardar sesión ahora", "document-save", TOOLS))
        for key, label, icon, submenu in items:
            root.appendChild(action_node(document, key, label, icon, submenu, pattern))
        atomic_write(HELPER, Path(__file__).read_bytes(), 0o700)
        install_templates()

    content = document.toxml(encoding="utf-8") + b"\n"
    backup(ACTIONS)
    atomic_write(ACTIONS, content)
    refresh()
    if remove:
        print("Acciones PP4MNK retiradas. Las plantillas se conservan.")
    else:
        print("Menú instalado. Haz clic derecho en el fondo del escritorio.")
        print("Si no aparecen las opciones o las plantillas, sal de la sesión y vuelve a entrar.")


def launch(*commands):
    for cmd in commands:
        if shutil.which(cmd[0]):
            os.execvp(cmd[0], cmd)
    raise RuntimeError(f"No se encontró {commands[0][0]}.")


def show_error(message):
    print(message, file=sys.stderr)
    for utility, args in (
        ("yad", ["--error", "--text=" + message]),
        ("zenity", ["--error", "--text=" + message]),
        ("xmessage", [message]),
    ):
        if shutil.which(utility):
            subprocess.run([utility, *args], check=False)
            break


def capture_area():
    if not all(shutil.which(command) for command in ("slop", "import")):
        launch(["xfce4-screenshooter", "-r"], ["tas"])
    selection = subprocess.run(
        ["slop", "-o", "-b", "4", "-c", "1,0,0,1", "-f", "%x %y %w %h"],
        stdout=subprocess.PIPE, text=True, check=False,
    )
    if selection.returncode or not selection.stdout.strip():
        return
    x, y, width, height = map(int, selection.stdout.split())
    if width <= 0 or height <= 0 or x < 0 or y < 0:
        raise RuntimeError("Selecciona un área dentro de la pantalla.")
    folder = user_dir("PICTURES", HOME_DIR / "Pictures")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    output = folder / f"Captura-{stamp}.png"
    time.sleep(0.18)
    try:
        subprocess.run(["import", "-window", "root", "-crop",
                        f"{width}x{height}+{x}+{y}", "+repage", str(output)], check=True)
    except subprocess.CalledProcessError:
        output.unlink(missing_ok=True)
        raise
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "Captura guardada", str(output)], check=False)


def save_session():
    if not save_available():
        raise RuntimeError("Guardar ahora requiere una sesión Puppy en PUPMODE 13.")
    message = "¿Guardar ahora los cambios pendientes de esta sesión Puppy?"
    prompts = (
        ["yad", "--question", "--text=" + message],
        ["zenity", "--question", "--text=" + message],
        ["xmessage", "-buttons", "Guardar:0,Cancelar:1", message],
    )
    for prompt in prompts:
        if shutil.which(prompt[0]):
            if subprocess.run(prompt, check=False).returncode == 0:
                launch(["save2flash"])
            return
    raise RuntimeError("No hay un diálogo gráfico para confirmar el guardado.")


def run_action(action):
    if action in ("es", "us", "gb"):
        subprocess.run(["setxkbmap", "-layout", action, "-variant", ""], check=True)
    elif action == "fusilli":
        launch(["fsm"])
    elif action == "ssd":
        launch(["pp4mnk-ssd-care", "--gui"])
    elif action == "monitor":
        launch(["xfce4-taskmanager"], ["xfce4-terminal", "-x", "top"],
               ["lxterminal", "-e", "top"], ["xterm", "-e", "top"])
    elif action == "capture":
        capture_area()
    elif action == "save":
        save_session()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--remove", action="store_true", help="retira las acciones PP4MNK")
    mode.add_argument("--action", choices=("es", "us", "gb", "fusilli", "ssd",
                                          "monitor", "capture", "save"))
    args = parser.parse_args()
    try:
        if args.action:
            run_action(args.action)
        else:
            configure(remove=args.remove)
    except (OSError, ValueError, RuntimeError, ExpatError, subprocess.SubprocessError) as err:
        if args.action and os.environ.get("DISPLAY"):
            show_error(str(err))
        else:
            print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
