from __future__ import annotations

from django.db import models
from django.db.models.manager import Manager


class TransactionQuerySet(models.QuerySet):  # pyright: ignore[reportMissingTypeArgument]
    pass


TransactionManager = Manager.from_queryset(TransactionQuerySet)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]


class Transaction(models.Model):
    pk = 0
    objects = TransactionManager()  # pyright: ignore[reportUnknownVariableType]

    def test(self) -> None:
        self.transactionlog_set  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]  # ty: ignore[missing-attribute]


class TransactionLog(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)


Transaction().test()
