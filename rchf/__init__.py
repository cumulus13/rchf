#!/usr/bin/env python3

# File: rchf/rchf/__init__.py
# Author: Hadi Cahyadi <cumulus13@gmail.com>
# Date: 2026-01-07
# Description: A beautifully styled argparse formatter with rich formatting and multi-config support
# License: MIT

from rich_argparse import RawDescriptionRichHelpFormatter, _lazy_rich as rr
from typing import ClassVar, Optional
from rich.syntax import Syntax
import argparse
import os
import sys
from envdot import load_env  # type: ignore
from pathlib import Path  # type: ignore


def get_config_file():
    config_file = None
    if sys.platform == 'win32':
        config_file_list = [
            Path(os.path.expandvars('%USERPROFILE%')) / '.rchf' / Path('.env'),

            Path(os.path.expandvars('%APPDATA%')) / '.rchf' / f"{Path(__file__).stem}.ini",
            Path(os.path.expandvars('%USERPROFILE%')) / '.rchf' / f"{Path(__file__).stem}.ini",

            Path(os.path.expandvars('%APPDATA%')) / '.rchf' / f"{Path(__file__).stem}.toml",
            Path(os.path.expandvars('%USERPROFILE%')) / '.rchf' / f"{Path(__file__).stem}.toml",

            Path(os.path.expandvars('%APPDATA%')) / '.rchf' / f"{Path(__file__).stem}.json",
            Path(os.path.expandvars('%USERPROFILE%')) / '.rchf' / f"{Path(__file__).stem}.json",

            Path(os.path.expandvars('%APPDATA%')) / '.rchf' / f"{Path(__file__).stem}.yml",
            Path(os.path.expandvars('%USERPROFILE%')) / '.rchf' / f"{Path(__file__).stem}.yml",

        ]
    else:    
        config_file_list = [
            Path(os.path.expanduser('~')) / '.rchf' / Path('.env'),
            Path(os.path.expanduser('~')) / '.config' / '.rchf' / Path('.env'),
            Path(os.path.expanduser('~')) / '.config' / Path('.env'),

            Path(os.path.expanduser('~')) / '.rchf' / f"{Path(__file__).stem}.ini",
            Path(os.path.expanduser('~')) / '.config' / '.rchf' / f"{Path(__file__).stem}.ini",
            Path(os.path.expanduser('~')) / '.config' / f"{Path(__file__).stem}.ini",
            
            Path(os.path.expanduser('~')) / '.rchf' / f"{Path(__file__).stem}.toml",
            Path(os.path.expanduser('~')) / '.config' / '.rchf' / f"{Path(__file__).stem}.toml",
            Path(os.path.expanduser('~')) / '.config' / f"{Path(__file__).stem}.toml",
            
            Path(os.path.expanduser('~')) / '.rchf' / f"{Path(__file__).stem}.json",
            Path(os.path.expanduser('~')) / '.config' / '.rchf' / f"{Path(__file__).stem}.json",
            Path(os.path.expanduser('~')) / '.config' / f"{Path(__file__).stem}.json",
            
            Path(os.path.expanduser('~')) / '.rchf' / f"{Path(__file__).stem}.yml",
            Path(os.path.expanduser('~')) / '.config' / '.rchf' / f"{Path(__file__).stem}.yml",
            Path(os.path.expanduser('~')) / '.config' / f"{Path(__file__).stem}.yml",
            
            ]
    for cf in config_file_list:
        if cf.is_file():
            config_file = cf
            break
        
    if config_file and not config_file.parent.is_dir():
        config_file.parent.mkdir(parents=True, exist_ok=True)

    config_file = config_file or Path(__file__).parent / Path('.env')

    return config_file

load_env(get_config_file())


class CustomRichHelpFormatter(RawDescriptionRichHelpFormatter):
    """A custom argparse.HelpFormatter with Rich support, custom syntax styling, and error handling."""

    def __init__(
        self,
        prog: str,
        epilog: Optional[str] = None,
        width: Optional[int] = None,
        max_help_position: int = 24,
        indent_increment: int = 2,
    ):
        super().__init__(
            prog,
            indent_increment=indent_increment,
            max_help_position=max_help_position,
            width=width,
        )
        if epilog is not None:
            self.epilog = epilog

    styles: ClassVar[dict[str, rr.StyleType]] = {
        "argparse.args": os.getenv("RCHF_ARGS", "bold #FFFF00"),
        "argparse.groups": os.getenv("RCHF_GROUPS", "#AA55FF"),
        "argparse.help": os.getenv("RCHF_HELP", "bold #00FFFF"),
        "argparse.metavar": os.getenv("RCHF_METAVAR", "bold #FF55FF"),
        "argparse.syntax": os.getenv("RCHF_SYNTAX", "underline"),
        "argparse.text": os.getenv("RCHF_TEXT", "white"),
        "argparse.prog": os.getenv("RCHF_PROG", "bold #00AAFF italic"),
        "argparse.default": os.getenv("RCHF_DEFAULT", "bold"),
        # Style used by rich_argparse when rendering parser.error(...) outputs
        "argparse.error": os.getenv("RCHF_ERROR", "bold #FF557F"),
    }

    def format_help(self) -> str:
        help_text = super().format_help()
        # Ensure a clean leading newline before Usage
        if not help_text.lstrip().startswith("Usage:"):
            idx = help_text.find("Usage:")
            if idx > 0:
                help_text = help_text[:idx] + "\n" + help_text[idx:]
            elif idx == 0:
                help_text = "\n" + help_text
        elif not help_text.startswith("\n"):
            help_text = "\n" + help_text
        return help_text

    def _rich_fill_text(self, text: rr.Text, width: int, indent: rr.Text) -> rr.Text:
        lines = text.plain.splitlines()
        return (
            rr.Text("\n").join(
                indent + rr.Text(line, style=text.style) for line in lines
            )
            + "\n\n"
        )

    def add_text(self, text):
        if text is argparse.SUPPRESS or text is None:
            return

        if isinstance(text, str):
            # Replace non-breaking spaces with standard space
            text_clean = text.replace("\xa0", " ")
            lines = text_clean.strip().splitlines()

            indent_len = max(2, getattr(self, "_current_indent", 2))
            indent = " " * indent_len

            # Detection: If all rows are shell commands (python, $, or indented)
            is_all_code = all(
                l.strip().startswith(("python", "$")) or l.startswith("  ")
                for l in lines
                if l.strip()
            )

            if len(lines) > 0 and (is_all_code or len(lines) > 1):
                # If the first line is a section title (not a command)
                if len(lines) > 1 and not (
                    lines[0].strip().startswith(("python", "$"))
                    or lines[0].startswith("  ")
                ):
                    self.add_renderable(rr.Text(lines[0], style="#007F74 bold"))
                    code_lines = lines[1:]
                else:
                    code_lines = lines

                code = "\n".join(f"{indent}{l.strip()}" for l in code_lines)
                if code.strip():
                    self.add_renderable(
                        Syntax(code, "bash", theme="fruity", line_numbers=False)
                    )
                return
            else:
                text = rr.Text(text_clean, style=self.styles["argparse.text"])

        super().add_text(text)


class RichArgumentParser(argparse.ArgumentParser):
    """
    ArgumentParser subclass that forces parser.error() to render in full Rich color 
    using CustomRichHelpFormatter styles.
    """

    def error(self, message: str):
        self.print_usage(sys.stderr)

        # Get configured error style from CustomRichHelpFormatter or environment
        error_style = CustomRichHelpFormatter.styles.get("argparse.error", "bold #FF557F")

        # Try rendering with Rich Console if available
        try:
            from rich.console import Console
            console = Console(stderr=True)
            console.print(f"\n[{error_style}]error: {message}[/]\n")
        except Exception:
            sys.stderr.write(f"\nerror: {message}\n")

        sys.exit(2)