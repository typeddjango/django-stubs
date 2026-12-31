from __future__ import annotations

from django.db import models
from django.db.models import F, Value
from django.db.models.functions import Left, LPad, Repeat, Replace, Right, RPad, Substr, Upper


class Article(models.Model):
    code = models.CharField(max_length=20)
    code_width = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    old_name = models.CharField(max_length=50)
    new_name = models.CharField(max_length=50)
    body = models.TextField()
    teaser_start = models.PositiveIntegerField()
    teaser_length = models.PositiveIntegerField()
    toc_width = models.PositiveIntegerField()
    toc_leader = models.CharField(max_length=1)
    rating = models.PositiveSmallIntegerField()


def text_functions_take_column_references_and_expressions() -> None:
    Article.objects.annotate(
        teaser=Left("body", F("teaser_length")),
        ending=Right("body", F("teaser_length")),
        excerpt=Substr("body", F("teaser_start"), F("teaser_length")),
        padded_code=LPad("code", F("code_width"), Value("0")),
        toc_line=RPad("title", F("toc_width"), F("toc_leader")),
        stars=Repeat(Value("*"), F("rating")),
        title_fixed=Replace("title", Upper("old_name"), F("new_name")),
        title_renamed=Replace("title", F("old_name"), F("new_name")),
    )
