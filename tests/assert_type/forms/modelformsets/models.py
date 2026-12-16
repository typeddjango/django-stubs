from __future__ import annotations

from typing import TYPE_CHECKING, assert_type

from django.db import models
from django.forms.models import BaseInlineFormSet, BaseModelFormSet, ModelForm

if TYPE_CHECKING:
    from django.contrib.contenttypes.forms import BaseGenericInlineFormSet
    from django.forms.models import ModelChoiceField, ModelChoiceIterator


class Author(models.Model):
    pass


class Book(models.Model):
    pass


class AuthorForm(ModelForm[Author]): ...


class BookForm(ModelForm[Book]): ...


def test_form_parameter_defaults_to_model_form() -> None:
    """`_ModelFormT` defaults to `ModelForm[_M]`, so the form parameter can be omitted."""

    implicit: BaseModelFormSet[Author] = BaseModelFormSet()
    explicit: BaseModelFormSet[Author, AuthorForm] = BaseModelFormSet()
    # `ty` doesn't substitute `_M` in the default yet, it infers `list[ModelForm[Unknown]]`.
    assert_type(implicit.saved_forms, "list[ModelForm[Author]]")
    assert_type(explicit.saved_forms, "list[AuthorForm]")


def test_inline_form_parameter_defaults_to_model_form(
    inline: BaseInlineFormSet[Book, Author],
    generic_inline: BaseGenericInlineFormSet[Book],
) -> None:
    assert_type(inline.saved_forms, "list[ModelForm[Book]]")
    assert_type(inline.save(), "list[Book]")
    assert_type(generic_inline.saved_forms, "list[ModelForm[Book]]")


def test_model_choice_iterator(field: ModelChoiceField[Author], iterator: ModelChoiceIterator[Author]) -> None:
    """`ModelChoiceIterator` is generic over the model of its field."""
    assert_type(field.iterator, "type[ModelChoiceIterator[Author]]")
    assert_type(iterator.field, "ModelChoiceField[Author]")
    assert_type(iterator.queryset, "models.QuerySet[Author]")


class AuthorFormSetBase(BaseModelFormSet[Author]): ...


class BookInlineFormSetBase(BaseInlineFormSet[Book, Author]): ...


def test_model_formset_factories_without_formset() -> None:
    from django.contrib.contenttypes.forms import generic_inlineformset_factory
    from django.forms.models import inlineformset_factory, modelformset_factory

    assert_type(modelformset_factory(Author, form=AuthorForm), "type[BaseModelFormSet[Author, AuthorForm]]")
    assert_type(inlineformset_factory(Author, Book, form=BookForm), "type[BaseInlineFormSet[Book, Author, BookForm]]")
    assert_type(generic_inlineformset_factory(Book, form=BookForm), "type[BaseGenericInlineFormSet[Book, BookForm]]")


def test_model_formset_factories_return_the_formset_passed_in() -> None:
    from django.contrib.contenttypes.forms import BaseGenericInlineFormSet, generic_inlineformset_factory
    from django.forms.models import inlineformset_factory, modelformset_factory

    class BookGenericFormSetBase(BaseGenericInlineFormSet[Book]): ...

    assert_type(modelformset_factory(Author, formset=AuthorFormSetBase), type[AuthorFormSetBase])
    assert_type(modelformset_factory(Author, AuthorForm, None, AuthorFormSetBase, 2), type[AuthorFormSetBase])

    assert_type(inlineformset_factory(Author, Book, formset=BookInlineFormSetBase), type[BookInlineFormSetBase])
    assert_type(inlineformset_factory(Author, Book, BookForm, BookInlineFormSetBase), type[BookInlineFormSetBase])

    assert_type(generic_inlineformset_factory(Book, formset=BookGenericFormSetBase), type[BookGenericFormSetBase])
    assert_type(generic_inlineformset_factory(Book, BookForm, BookGenericFormSetBase), type[BookGenericFormSetBase])
