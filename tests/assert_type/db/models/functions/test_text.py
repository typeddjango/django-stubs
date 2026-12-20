from __future__ import annotations

from django.db.models import F, Value
from django.db.models.functions import Left, LPad, Repeat, Replace, Right, RPad, Substr, Upper


def text_functions_accept_f_and_expression_arguments() -> None:
    Left("title", F("size"))
    Right("title", F("size"))
    LPad("title", F("size"), F("filler"))
    RPad("title", F("size"), Value("*"))
    Repeat("filler", F("size"))
    Replace("title", F("old"), F("new"))
    Replace("title", Upper("old"))
    Substr("title", F("start"), F("size"))
