from __future__ import annotations

from typing import assert_type

from django.forms import Form
from django.forms.formsets import BaseFormSet, formset_factory


def test_in_operator(formset: BaseFormSet[Form], form: Form) -> None:
    assert_type(form in formset, bool)


class ContactForm(Form): ...


ContactFormSet = formset_factory(ContactForm)
assert_type(ContactFormSet, type[BaseFormSet[ContactForm]])
assert_type(ContactFormSet().forms, list[ContactForm])
assert_type(ContactFormSet()[0], ContactForm)
assert_type(ContactFormSet()[:1], list[ContactForm])


class ContactFormSetBase(BaseFormSet[ContactForm]):
    @classmethod
    def initial_for(cls, names: list[str]) -> list[dict[str, str]]:
        return [{"name": name} for name in names]


CustomContactFormSet = formset_factory(ContactForm, formset=ContactFormSetBase)
assert_type(CustomContactFormSet, type[ContactFormSetBase])
assert_type(CustomContactFormSet.initial_for(["a"]), list[dict[str, str]])
assert_type(formset_factory(ContactForm, ContactFormSetBase, 2), type[ContactFormSetBase])


class AddressForm(Form): ...


# Should be an error, as AddressForm isn't ContactFormSetBase's form, but a type variable's bound
# can't use another type variable: https://github.com/python/typing/issues/1226
assert_type(formset_factory(AddressForm, formset=ContactFormSetBase), type[ContactFormSetBase])
