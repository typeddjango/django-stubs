from __future__ import annotations

from typing import TYPE_CHECKING, Any, Never

from django.core.management.base import BaseCommand
from typing_extensions import override

if TYPE_CHECKING:
    from io import TextIOBase

    from django.core.management.base import CommandParser


def parser_error_never_returns(parser: CommandParser) -> Never:
    parser.error("boom")


class DeleteOperation:
    def __init__(self, *, out: TextIOBase, err: TextIOBase) -> None:
        self.out = out
        self.err = err


class DeleteExpiredCommand(BaseCommand):
    @override
    def handle(self, *args: Any, **options: Any) -> None:
        DeleteOperation(out=self.stdout, err=self.stderr)
