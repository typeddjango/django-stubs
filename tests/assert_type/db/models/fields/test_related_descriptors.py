from __future__ import annotations

from typing import ClassVar, assert_type

from django.db import models
from django.db.models.fields.related_descriptors import ManyRelatedManager, RelatedManager, ReverseManyToOneDescriptor
from typing_extensions import TypeVar

_To = TypeVar("_To", bound=models.Model)


class Other(models.Model):
    explicit_descriptor: ClassVar[ReverseManyToOneDescriptor[MyModel]]


class MyModel(models.Model):
    rel = models.ForeignKey[Other, Other](Other, on_delete=models.CASCADE, related_name="explicit_descriptor")


assert_type(Other().explicit_descriptor, RelatedManager[MyModel])


class CustomDescriptor(ReverseManyToOneDescriptor[MyModel]):
    def custom_method(self) -> int:
        raise NotImplementedError


class WithCustomDescriptor(models.Model):
    custom_descriptor: ClassVar[CustomDescriptor]


# Class-level access returns `Self`, preserving descriptor subclasses and their members
assert_type(WithCustomDescriptor.custom_descriptor, CustomDescriptor)
assert_type(WithCustomDescriptor.custom_descriptor.custom_method(), int)


class PassThroughDescriptor(ReverseManyToOneDescriptor[_To]): ...


class WithPassThroughDescriptor(models.Model):
    passthrough_descriptor: ClassVar[PassThroughDescriptor[MyModel]]


# Class-level access returns `Self`, preserving a generic subclass and its parameterization
assert_type(WithPassThroughDescriptor.passthrough_descriptor, PassThroughDescriptor[MyModel])

assert_type(MyModel._default_manager.__class__, type[models.Manager[MyModel]])


class Membership(models.Model):
    person = models.ForeignKey("Person", on_delete=models.CASCADE)
    team = models.ForeignKey("Team", on_delete=models.CASCADE)


class Person(models.Model): ...


class Team(models.Model):
    members = models.ManyToManyField(Person, through=Membership)
    fans = models.ManyToManyField(Person, related_name="+")


# A manager annotated without a through model accepts any through model
def accepts_any_through_model(manager: ManyRelatedManager[Person]) -> None:
    assert_type(manager.through, type[models.Model])


accepts_any_through_model(Team().members)
accepts_any_through_model(Team().fans)
