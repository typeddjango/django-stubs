from __future__ import annotations

from typing import TYPE_CHECKING, Never

if TYPE_CHECKING:
    from io import TextIOBase

    from django.core.management.base import BaseCommand, CommandParser


def parser_error_never_returns(parser: CommandParser) -> Never:
    parser.error("boom")


def output_wrapper_is_text_io_base(command: BaseCommand) -> TextIOBase:
    return command.stdout
