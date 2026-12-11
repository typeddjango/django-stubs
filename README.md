<img src="https://raw.githubusercontent.com/typeddjango/django-stubs/master/logo.svg" alt="django-stubs">

[![test](https://github.com/typeddjango/django-stubs/actions/workflows/test.yml/badge.svg?branch=master&event=push)](https://github.com/typeddjango/django-stubs/actions/workflows/test.yml)
[![Sponsor](https://shields.io/badge/sponsor-opencollective-blue?logo=opencollective)](https://opencollective.com/typeddjangoorg/contribute)
[![StackOverflow](https://shields.io/badge/ask-stackoverflow-orange?logo=stackoverflow)](https://stackoverflow.com/questions/tagged/django-stubs?tab=Active)

This package contains [type stubs](https://www.python.org/dev/peps/pep-0561/) and a custom mypy plugin to provide more precise static types and type inference for Django framework. Django uses some Python "magic" that makes having precise types for some code patterns problematic. This is why we need this project. The final goal is to be able to get precise types for most common patterns.

## Supported type checkers

- mypy: full and complete support with multiple advanced features with our custom mypy plugin, checked in CI
- pyright: basic support, checked in CI
- pyrefly: basic support, checked in CI
- ty: basic support, checked in CI

## Installation

### ty, pyrefly, pyright

```bash
pip install django-stubs
```

### MyPy

```bash
pip install 'django-stubs[compatible-mypy]'
```

To make mypy aware of the plugin, you need to add

```ini
[mypy]
plugins =
    mypy_django_plugin.main

[mypy.plugins.django-stubs]
django_settings_module = "myproject.settings"
```

in your `mypy.ini` or `setup.cfg` [file](https://mypy.readthedocs.io/en/latest/config_file.html).

[pyproject.toml](https://mypy.readthedocs.io/en/stable/config_file.html#using-a-pyproject-toml-file) configurations are also supported:

```toml
[tool.mypy]
plugins = ["mypy_django_plugin.main"]

[tool.django-stubs]
django_settings_module = "myproject.settings"
```

Two things happening here:

1. We need to explicitly list our plugin to be loaded by `mypy`
2. You can either specify `django_settings_module` as seen above, or let `django_stubs` use the `DJANGO_SETTINGS_MODULE` variable from your environment.

This fully working [typed boilerplate](https://github.com/wemake-services/wemake-django-template) can serve you as an example.

## Version compatibility

We rely on different `django` and `mypy` versions:

| django-stubs   | Mypy version | Django version | Django partial support | Python version |
|----------------|--------------|----------------|------------------------|----------------|
| 6.1.3          | 1.16 - 2.4   | 6.1            | 6.0, 5.2               | 3.11 - 3.15    |
| 6.1.2          | 1.13 - 2.4   | 6.1            | 6.0, 5.2               | 3.11 - 3.14    |
| 6.1.1          | 1.13 - 2.3   | 6.1            | 6.0, 5.2               | 3.11 - 3.14    |
| 6.1.0          | 1.13 - 2.3   | 6.1            | 6.0, 5.2               | 3.11 - 3.14    |
| 6.0.9          | 1.13 - 2.3   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.8          | 1.13 - 2.3   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.7          | 1.13 - 2.3   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.6          | 1.13 - 2.1   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.5          | 1.13 - 2.1   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.4          | 1.13 - 2.0   | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.3          | 1.13 - 1.20  | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.2          | 1.13 - 1.20  | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.1          | 1.13 - 1.19  | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 6.0.0          | 1.13 - 1.19  | 6.0            | 5.2, 5.1, 5.0          | 3.10 - 3.14    |
| 5.2.9          | 1.13 - 1.19  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.8          | 1.13 - 1.19  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.7          | 1.13 - 1.18  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.6          | 1.13 - 1.18  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.5          | 1.13 - 1.18  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.4          | 1.13 - 1.18  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.3          | 1.13 - 1.18  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.2          | 1.13 - 1.17  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.1          | 1.13 - 1.16  | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |
| 5.2.0          | 1.13+        | 5.2            | 5.1, 5.0               | 3.10 - 3.13    |

What "partial" support means, and why we don't pin to the exact Django/mypy version, is explained in
https://github.com/typeddjango/django-stubs/discussions/2101#discussioncomment-9276632.

If your installed `mypy` is outside the supported range above, the mypy plugin prints a non-fatal
warning to stderr and continues anyway (a `mypy` one release ahead of or behind the range usually
works, it just isn't tested by us). To silence it for good, install a compatible version with
`pip install 'django-stubs[compatible-mypy]'`.

## Sponsors

[![Sponsors](https://opencollective.com/typeddjangoorg/tiers/sponsors.svg?width=890)](https://opencollective.com/typeddjangoorg)

[![Backers](https://opencollective.com/typeddjangoorg/tiers/backers.svg?width=890&avatarHeight=35)](https://opencollective.com/typeddjangoorg)

## Features

### Type checking of Model Meta attributes

> [!NOTE]
> If you are using the mypy plugin and have `django_stub_ext` installed, your model `Meta` classes
> will be automatically type-checked without further changes.

By inheriting from the `TypedModelMeta` class, you can ensure you're using correct types for
attributes:

```python
from django.db import models
from django_stubs_ext.db.models import TypedModelMeta


class MyModel(models.Model):
    example = models.CharField(max_length=100)

    class Meta(TypedModelMeta):
        ordering = ["example"]
        constraints = [
            models.UniqueConstraint(fields=["example"], name="unique_example"),
        ]
```

### Other typed base classes

* `django_stubs_ext.db.router.TypedDatabaseRouter` can be used as base when implementing custom database routers.

## Settings

django-stubs has a few settings, which you can list in:

* `pyproject.toml`, under the table `[tool.django-stubs]`
* `mypy.ini` under the table `[mypy.plugins.django-stubs]`

The supported settings are:

- `django_settings_module`, a string, default to `os.getenv(DJANGO_SETTINGS_MODULE)`.

  Specify the import path of your settings module, the same as Django’s [`DJANGO_SETTINGS_MODULE` environment variable](https://docs.djangoproject.com/en/stable/topics/settings/#designating-the-settings).

- `strict_settings`, a boolean, default `true`.

  Set to `false` if using dynamic settings, as [described below](https://github.com/typeddjango/django-stubs#how-to-use-a-custom-library-to-handle-django-settings).

- `strict_model_abstract_attrs`, a boolean, default `true`.

  Set to `false` if you want to keep `.objects`, `.DoesNotExist`, `.NotUpdated`, and
  `.MultipleObjectsReturned` attributes on `models.Model` type.
  [See here why](https://github.com/typeddjango/django-stubs?tab=readme-ov-file#how-to-use-typemodel-annotation-with-objects-attribute)
  this is dangerous to do by default.


## FAQ

<details>
<summary>

### Is this an official Django project?

</summary>

No, it is not. We are independent from Django at the moment.
There's a [proposal](https://github.com/django/deps/pull/65) to merge our project into the Django itself.
You can show your support by liking the PR.

</details>

<details>
<summary>

### Is it safe to use this in production?

</summary>

Yes, it is! This project does not affect your runtime at all.
It only affects `mypy` type checking process.

But, it does not make any sense to use this project without `mypy`.

</details>

<details>
<summary>

### mypy crashes when I run it with this plugin installed

</summary>

The current implementation uses Django's runtime to extract information about models, so it might crash if your installed apps or `models.py` are broken.

In other words, if your `manage.py runserver` crashes, mypy will crash too.
You can also run `mypy` with [`--tb`](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-show-traceback)
option to get extra information about the error.

</details>

<details>
<summary>

### I cannot use QuerySet or Manager with type annotations

</summary>

You can get a `TypeError: 'type' object is not subscriptable`
when you will try to use `QuerySet[MyModel]`, `Manager[MyModel, MyQuerySet]` or some other Django-based Generic types.

This happens because these Django classes do not support [`__class_getitem__`](https://www.python.org/dev/peps/pep-0560/#class-getitem) magic method in runtime.

1. You can go with our [`django_stubs_ext`](https://github.com/typeddjango/django-stubs/tree/master/ext) helper, that patches all the types we use as Generic in django.

   Install it:

   ```bash
   pip install django-stubs-ext  # as a production dependency
   ```

   And then place in your top-level settings:

   ```python
   import django_stubs_ext

   django_stubs_ext.monkeypatch()
   ```

   You can add extra types to patch with `django_stubs_ext.monkeypatch(extra_classes=[YourDesiredType])`

   **If you use generic symbols in `django.contrib.auth.forms`**, you will have to do the monkeypatching
   manually in your first [`AppConfig.ready`](https://docs.djangoproject.com/en/stable/ref/applications/#django.apps.AppConfig.ready).
   This is currently required because `django.contrib.auth.forms` cannot be imported until django is initialized.

    ```python
    import django_stubs_ext
    from django.apps import AppConfig


    class ClientsConfig(AppConfig):
        name = "clients"

        def ready(self) -> None:
            from django.contrib.auth.forms import SetPasswordMixin, SetUnusablePasswordMixin

            # For Django version prior to 5.1, use `extra_classes=[SetPasswordForm, AdminPasswordChangeForm]` instead.
            django_stubs_ext.monkeypatch(extra_classes=[SetPasswordMixin, SetUnusablePasswordMixin])
    ```


2. You can use strings instead: `'QuerySet[MyModel]'` and `'Manager[MyModel, MyQuerySet]'`, this way it will work as a type for `mypy` and as a regular `str` in runtime.

</details>

<details>
<summary>

### How can I create a HttpRequest that's guaranteed to have an authenticated user?

</summary>

Django's built in [`HttpRequest`](https://docs.djangoproject.com/en/stable/ref/request-response/#django.http.HttpRequest) has the attribute `user` that resolves to the type `User | AnonymousUser` where `User` is the user model specified by the `AUTH_USER_MODEL` setting.

If you want a `HttpRequest` that you can type-annotate with where you know that the user is authenticated you can subclass the normal `HttpRequest` class like so:

```python
from django.http import HttpRequest
from my_user_app.models import MyUser


class AuthenticatedHttpRequest(HttpRequest):
    user: MyUser
```

And then use `AuthenticatedHttpRequest` instead of the standard `HttpRequest` for when you know that the user is authenticated. For example in views using the `@login_required` decorator.

</details>

<details>
<summary>

### Why am I getting incompatible return type errors on my custom managers?

</summary>

If you declare your custom managers without generics and override built-in
methods you might see an error message about incompatible error messages,
something like this:

```python
from django.db import models


class MyManager(models.Manager):
    def create(self, **kwargs) -> "MyModel":
        pass
```

will cause this error message:

> error: Return type "MyModel" of "create" incompatible with return type "_T" in supertype "BaseManager"

This is happening because the `Manager` class is generic, but without
specifying generics the built-in manager methods are expected to return the
generic type of the base manager, which is any model. To fix this issue you
should declare your manager with your model as the type variable:

```python
class MyManager(models.Manager["MyModel"]): ...
```

The same applies to a manager that overrides `get_queryset` with a custom queryset, which is
also generic. Declared without generics:

```python
class MyQuerySet(models.QuerySet): ...


class MyManager(models.Manager):
    def get_queryset(self) -> MyQuerySet:
        return MyQuerySet(self.model, using=self._db)
```

you get a similar error:

> error: Return type "MyQuerySet[Any, Any]" of "get_queryset" incompatible with return type "_QS" in supertype "django.db.models.manager.BaseManager"

To fix this issue, pass the model to **both** the queryset and the manager, and the queryset to the manager:

```python
class MyQuerySet(models.QuerySet["MyModel"]): ...


class MyManager(models.Manager["MyModel", MyQuerySet]):
    def get_queryset(self) -> MyQuerySet:
        return MyQuerySet(self.model, using=self._db)
```

If one manager is shared by several models, keep the model as a type variable and bind it
in a per-model subclass, which every type checker understands without the plugin:

```python
from typing import TypeVar

_M = TypeVar("_M", bound=models.Model)


class MyQuerySet(models.QuerySet[_M]): ...


class MyManager(models.Manager[_M, MyQuerySet[_M]]):
    def get_queryset(self) -> MyQuerySet[_M]:
        return MyQuerySet(self.model, using=self._db)


class BookManager(MyManager["Book"]): ...


class Book(models.Model):
    objects = BookManager()  # Book.objects.filter() is MyQuerySet[Book]
```

> [!NOTE]
> More generally, specifying generics is **required** to get proper type-checking around django's ORM.
> Once your managers are parametrized, chains such as `Book.objects.filter(...)` become precisely typed,
> so code that used to go through `Any` (for instance attributes added by `annotate` inside a queryset
> method) may now report errors that were previously hidden.

</details>

<details>
<summary>

### Why are my custom queryset methods lost after `values()` or `values_list()`?

</summary>

These methods change the row type of the queryset, so they return a plain `QuerySet` by default.
To keep your custom queryset class, give it a row type variable defaulting to the model:

```python
from typing_extensions import Self, TypeVar

_M = TypeVar("_M", bound=models.Model)
_Row = TypeVar("_Row", default=_M)


class BookQuerySet(models.QuerySet[_M, _Row]):
    def published(self) -> Self:
        return self.filter(is_published=True)


class Book(models.Model):
    title = models.CharField(max_length=100)
    is_published = models.BooleanField()
    objects = BookQuerySet.as_manager()


Book.objects.values("title").published()  # BookQuerySet[Book, TypedDict({'title': str})]
```

> [!NOTE]
> This relies on the mypy plugin. Other type checkers still return a plain `QuerySet`,
> as typing cannot express "`Self` with another row type" ([python/typing#548](https://github.com/python/typing/issues/548)).

</details>

<details>
<summary>

### How do I annotate cases where I called QuerySet.annotate?

</summary>

Django-stubs provides a special type, `django_stubs_ext.WithAnnotations[Model, <Annotations>]`, which indicates that
the `Model` has been annotated, meaning it requires extra attributes on the model instance.

You should provide a `TypedDict` of these attributes, e.g. `WithAnnotations[MyModel, MyTypedDict]`, to specify which
annotated attributes are present.

Currently, the mypy plugin can recognize that specific names were passed to `QuerySet.annotate` and
include them in the type, but does not record the types of these attributes.

The knowledge of the specific annotated fields is not yet used in creating more specific types for `QuerySet`'s
`values`, `values_list`, or `filter` methods, however knowledge that the model was annotated _is_ used to create a
broader type result type for `values`/`values_list`, and to allow `filter`ing on any field.

```python
from typing import TypedDict
from django_stubs_ext import WithAnnotations
from django.db import models
from django.db.models.expressions import Value


class MyModel(models.Model):
    username = models.CharField(max_length=100)


class MyTypedDict(TypedDict):
    foo: str


def func(m: WithAnnotations[MyModel, MyTypedDict]) -> str:
    print(m.bar)  # Error, since field "bar" is not in MyModel or MyTypedDict.
    return m.foo  # OK, since we said field "foo" was allowed


func(MyModel.objects.annotate(foo=Value("")).get(id=1))  # OK
func(MyModel.objects.annotate(bar=Value("")).get(id=1))  # Error
```

You can also use `WithAnnotations` in custom `QuerySet` methods by making the queryset generic over a
model `TypeVar`. This way the return type stays accurate through chained calls and manager access:

> [!NOTE]
> This example relies on the mypy plugin, which types `Manager.from_queryset` and `WithAnnotations`.
> pyright, pyrefly and ty see `Product.objects` as an unparametrized `Manager` here.

```python
from typing import TypeVar, TypedDict
from django.db import models
from django.db.models import Manager
from django_stubs_ext import WithAnnotations


class SalesDict(TypedDict):
    total_sales: int


_Model = TypeVar("_Model", bound=models.Model, covariant=True)


class ProductQuerySet(models.QuerySet[_Model]):
    def with_sales(self) -> "ProductQuerySet[WithAnnotations[_Model, SalesDict]]":
        return self.annotate(total_sales=models.Sum("order__amount"))


ProductManager = Manager.from_queryset(ProductQuerySet)


class Product(models.Model):
    name = models.CharField(max_length=100)
    objects = ProductManager()


product = Product.objects.with_sales().get(id=1)
product.total_sales  # OK, int
product.name  # OK, str
```

</details>

<details>
<summary>

### Why am I getting incompatible argument type mentioning `_StrPromise`?

</summary>

The lazy translation functions of Django (such as `gettext_lazy`) return a `Promise` instead of `str`. These two types [cannot be used interchangeably](https://github.com/typeddjango/django-stubs/pull/1139#issuecomment-1232167698). The return type of these functions was therefore [changed](https://github.com/typeddjango/django-stubs/pull/689) to reflect that.

If you encounter this error in your own code, you can either cast the `Promise` to `str` (causing the translation to be evaluated), or use the `StrPromise` or `StrOrPromise` types from `django-stubs-ext` in type hints. Which solution to choose depends depends on the particular case. See [working with lazy translation objects](https://docs.djangoproject.com/en/stable/topics/i18n/translation/#working-with-lazy-translation-objects) in the Django documentation for more information.

If this is reported on Django code, please report an issue or open a pull request to fix the type hints.

</details>

<details>
<summary>

### How do I annotate a test client response?

</summary>

The test client adds attributes such as `context`, `templates` and `json()` to its responses, so `HttpResponse` is not enough.
Use `ClientResponse`, or `AsyncClientResponse` for `AsyncClient`, from `django-stubs-ext`:

```python
from django_stubs_ext import ClientResponse


def assert_has_form(response: ClientResponse) -> None:
    assert "form" in response.context
```

</details>

<details>
<summary>

### How to use a custom library to handle Django settings?

</summary>

Using something like [`django-split-settings`](https://github.com/wemake-services/django-split-settings) or [`django-configurations`](https://github.com/jazzband/django-configurations) will make it hard for mypy to infer your settings.

This might also be the case when using something like:

```python
try:
    from .local_settings import *
except Exception:
    pass
```

So, mypy would not like this code:

```python
from django.conf import settings

settings.CUSTOM_VALUE  # E: 'Settings' object has no attribute 'CUSTOM_VALUE'
```

To handle this corner case we have a special setting `strict_settings` (`True` by default),
you can switch it to `False` to always return `Any` and not raise any errors if runtime settings module has the given value,
for example `pyproject.toml`:

```toml
[tool.django-stubs]
strict_settings = false
```

or `mypy.ini`:

```ini
[mypy.plugins.django-stubs]
strict_settings = false
```

And then:

```python
from typing import reveal_type

# Works:
reveal_type(settings.EXISTS_AT_RUNTIME)  # N: Any

# Errors:
reveal_type(settings.MISSING)  # E: 'Settings' object has no attribute 'MISSING'
```

</details>

<details>
<summary>

### How to use `type[Model]` annotation with `.objects` attribute?

</summary>

Let's say you have a function similar to this one,
which accepts a model type and accesses its `.object` attribute:

```python
from django.db import models


def assert_zero_count(model_type: type[models.Model]) -> None:
    assert model_type.objects.count() == 0
```

This code will raise an error from mypy:

```
error: "type[Model]" has no attribute "objects"  [attr-defined]
```

It is a common problem: some `type[models.Model]` types won't have `.objects` available.
Notable example: [abstract models](https://docs.djangoproject.com/en/stable/topics/db/models/#abstract-base-classes).
See [the reasoning here](https://github.com/typeddjango/django-stubs/issues/1684).

So, instead for the general case you should write:

```python
def assert_zero_count(model_type: type[models.Model]) -> None:
    assert model_type._default_manager.count() == 0
```

Configurable with `strict_model_abstract_attrs = false` to skip removing `.objects`,
`.DoesNotExist`, `.NotUpdated`, and `.MultipleObjectsReturned` attributes from `model.Model` if
you are using our mypy plugin.

Use this setting on your own risk, because it can hide valid errors.

</details>

<details>
<summary>

### How do I annotate `apps` in a `RunPython` migration?

</summary>

Use `StateApps`, not `Apps`:

```python
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.migrations.state import StateApps


def forwards(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    Book = apps.get_model("myapp", "Book")  # type[Any]
```

In a migration, `get_model()` returns the model as it was at that point in your migration history,
not the one in your current `models.py`.
With `Apps`, our mypy plugin types it as your current model, so fields added or removed since then are typed wrong.
With `StateApps`, it returns `type[Any]`: the historical model only exists once Django replays your migrations, which a type checker can't do.

</details>

<details>
<summary>

### Do I need to annotate reverse relations?

</summary>

Not if you use our mypy plugin. It reads your app registry and declares every reverse accessor for you, as
`RelatedManager[Model]`, or `ManyRelatedManager[Model, Through]` for a `ManyToManyField`.

pyright, pyrefly and ty do not run the plugin, so under those you declare them yourself.
Reach for `RelatedManager` rather than `Manager`: a reverse accessor is read from a model instance, whereas a regular manager such as `objects` only exists on the model class.

```python
from django.db import models
from django_stubs_ext.db.models.manager import ManyRelatedManager, RelatedManager


class Article(models.Model):
    category_set: RelatedManager[Category]
    tags: ManyRelatedManager[Tag, ArticleTag]
```

Make sure to import symbols from `django_stubs_ext.db.models.manager`. Django dynamically create these so they cannot be imported directly

If the related model's default manager uses a custom queryset, pass it as the second argument so that
`article.category_set.filter()` returns it rather than a plain `QuerySet`. The mypy plugin does this for you.

```python
class CategoryQuerySet(models.QuerySet["Category"]): ...


class Article(models.Model):
    category_set: RelatedManager[Category, CategoryQuerySet]
```

`ManyRelatedManager` does not take a queryset argument: a `ManyToManyField` accessor always returns a plain `QuerySet`.

</details>

<details>
<summary>

### How to type a custom `models.Field`?

</summary>

> [!NOTE]
> This require type generic support, see <a href="#i-cannot-use-queryset-or-manager-with-type-annotations">this section</a> to enable it.


Django `models.Field` (and subclasses) are generic types with two parameters:
- `_ST_contra`: type that can be used when setting a value
- `_GT_co`: type that will be returned when getting a value

The `null=...` flag is resolved at the call site by the fields' constructor overloads. For ex:
- `IntegerField()` and `IntegerField(null=False)` are an `IntegerField[float | int | str, int]`.
- `IntegerField(null=True)` is an `IntegerField[float | int | str | None, int | None]`.

When defining a custom field subclass, you have to declare the type parameters' defaults yourself.
For ex a custom integer field repeats the ones of `IntegerField`:

```python
from typing_extensions import TypeVar, assert_type
from django.db import models

_ST_contra = TypeVar("_ST_contra", contravariant=True, default=float | int | str)
_GT_co = TypeVar("_GT_co", covariant=True, default=int)


class MyIntegerField(models.IntegerField[_ST_contra, _GT_co]):
    pass


class User(models.Model):
    custom_int = MyIntegerField()
    custom_int_nullable = MyIntegerField(null=True)


assert_type(User().custom_int, int)
assert_type(User().custom_int_nullable, int | None)
```

> [!IMPORTANT]
> The constructor overloads inherited from `IntegerField` are not enough in two cases, where you have to redefine them yourself as shown below:
>
> - **With pyright, or mypy without the plugin**: they don't solve a subclass's type parameters from inherited overloads yet, so `MyIntegerField(null=True)` stays non-nullable.
>   See [pyright#11989](https://github.com/microsoft/pyright/issues/11989) and [mypy#22395](https://github.com/python/mypy/issues/22395).
>   A [typing spec proposal](https://discuss.python.org/t/proposal-specialize-generic-subclass-from-inherited-init-s-self-annotation/109979) was opened to settle and hopefully make this workaround unnecessary.
> - **When the field changes the types of its parent**, for ex with `default=int` on `_ST_contra` to restrict the setter to `int`: the inherited `null=True` overload resolves to the parent's types, so the nullable field would accept `float` and `str` again.

```python
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, overload
from typing_extensions import TypeVar, Unpack, assert_type, deprecated
from django.db import models

if TYPE_CHECKING:
    # A type-check-only `TypedDict` of the keyword arguments shared by every `Field`
    from django.db.models.fields import FieldInitKwargs

_ST_contra = TypeVar("_ST_contra", contravariant=True, default=float | int | str)
_GT_co = TypeVar("_GT_co", covariant=True, default=int)


class MyIntegerField(models.IntegerField[_ST_contra, _GT_co]):
    # `MyIntegerField()` or `MyIntegerField(null=False)`: keeps the type var defaults.
    @overload
    def __init__(
        self,
        verbose_name: str | None = None,
        name: str | None = None,
        *,
        null: Literal[False] = False,
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `MyIntegerField(null=True)`: the `self` annotation gives the nullable type.
    @overload
    def __init__(
        self: MyIntegerField[float | int | str | None, int | None],
        verbose_name: str | None = None,
        name: str | None = None,
        *,
        null: Literal[True],
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `Sub(null=True)` for `class Sub(MyIntegerField): ...`: its bound types can't match the overload above.
    @overload
    def __init__(
        self,
        verbose_name: str | None = None,
        name: str | None = None,
        *,
        null: Literal[True],
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `MyIntegerField(null=flag)` with `flag: bool`. Stays last, as `bool` also matches `True`.
    @overload
    @deprecated("`null` must be a literal `True` or `False` for the field type to be inferred")
    def __init__(
        self,
        verbose_name: str | None = None,
        name: str | None = None,
        *,
        null: bool,
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)


class User(models.Model):
    custom_int = MyIntegerField()
    custom_int_nullable = MyIntegerField(null=True)


assert_type(User().custom_int, int)
assert_type(User().custom_int_nullable, int | None)
```

If your field adds its own constructor arguments, declare them explicitly next to `null` in each overload.

</details>

<details>
<summary>

### How to type a custom `ArrayField`?

</summary>

`ArrayField` reads its element types from `base_field`. For ex:
- `ArrayField(models.IntegerField())` is an `ArrayField[Sequence[float | int | str], list[int]]`.
- `ArrayField(models.IntegerField(), null=True)` is an `ArrayField[Sequence[float | int | str] | None, list[int] | None]`.

A subclass that changes the container binds the type parameters, and no longer reads the element types:

```python
from typing import Any
from typing_extensions import assert_type
from django.contrib.postgres.fields import ArrayField
from django.db import models


class SetArrayField(ArrayField[set[Any], set[Any]]):
    pass


class Post(models.Model):
    tag_ids = SetArrayField(models.IntegerField())


assert_type(Post().tag_ids, set[Any])
```

A subclass that keeps the list container follows the [custom field section](#how-to-type-a-custom-modelsfield), with `Sequence[Any]` and `list[Any]` as the type parameters' defaults.

> [!IMPORTANT]
> With pyright or mypy, even with the plugin, such a subclass reads as `list[Any]`, also when `null=True`.
> Redefine the constructor overloads of `ArrayField`, as shown below.

```python
from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Literal, overload
from typing_extensions import TypeVar, Unpack, assert_type, deprecated
from django.contrib.postgres.fields import ArrayField
from django.db import models

if TYPE_CHECKING:
    from django.db.models.fields import FieldInitKwargs

_ST_contra = TypeVar("_ST_contra", contravariant=True, default=Sequence[Any])
_GT_co = TypeVar("_GT_co", covariant=True, default=list[Any])
_ElemST = TypeVar("_ElemST")
_ElemGT = TypeVar("_ElemGT")


class MyArrayField(ArrayField[_ST_contra, _GT_co]):
    # `MyArrayField(models.IntegerField())`: the element types come from `base_field`.
    @overload
    def __init__(
        self: MyArrayField[Sequence[_ElemST], list[_ElemGT]],
        base_field: models.Field[_ElemST, _ElemGT],
        size: int | None = None,
        *,
        verbose_name: str | None = None,
        name: str | None = None,
        null: Literal[False] = False,
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `MyArrayField(models.IntegerField(), null=True)`: the same element types, in the nullable containers.
    @overload
    def __init__(
        self: MyArrayField[Sequence[_ElemST] | None, list[_ElemGT] | None],
        base_field: models.Field[_ElemST, _ElemGT],
        size: int | None = None,
        *,
        verbose_name: str | None = None,
        name: str | None = None,
        null: Literal[True],
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `Sub(models.IntegerField())` for `class Sub(MyArrayField[set[Any], set[Any]]): ...`: neither above matches.
    @overload
    def __init__(
        self,
        base_field: models.Field[Any, Any],
        size: int | None = None,
        *,
        verbose_name: str | None = None,
        name: str | None = None,
        null: Literal[False] = False,
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `Sub(models.IntegerField(), null=True)` for the same subclass, kept off the deprecated overload.
    @overload
    def __init__(
        self,
        base_field: models.Field[Any, Any],
        size: int | None = None,
        *,
        verbose_name: str | None = None,
        name: str | None = None,
        null: Literal[True],
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    # `MyArrayField(models.IntegerField(), null=flag)` with `flag: bool`. Stays last, as `bool` also matches `True`.
    @overload
    @deprecated("`null` must be a literal `True` or `False` for the field type to be inferred")
    def __init__(
        self,
        base_field: models.Field[Any, Any],
        size: int | None = None,
        *,
        verbose_name: str | None = None,
        name: str | None = None,
        null: bool,
        primary_key: bool = False,
        max_length: int | None = None,
        db_default: Any = ...,
        **kwargs: Unpack[FieldInitKwargs],
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)


class Post(models.Model):
    scores = MyArrayField(models.IntegerField())
    scores_nullable = MyArrayField(models.IntegerField(), null=True)


assert_type(Post().scores, list[int])
assert_type(Post().scores_nullable, list[int] | None)
```

</details>

## Related projects

- [`awesome-python-typing`](https://github.com/typeddjango/awesome-python-typing) - Awesome list of all typing-related things in Python.
- [`djangorestframework-stubs`](https://github.com/typeddjango/djangorestframework-stubs) - Stubs for Django REST Framework.
- [`pytest-mypy-plugins`](https://github.com/typeddjango/pytest-mypy-plugins) - `pytest` plugin that we use for testing `mypy` stubs and plugins.
- [`wemake-django-template`](https://github.com/wemake-services/wemake-django-template) - Create new typed Django projects in seconds.
- [`django-modern-rest`](https://github.com/wemake-services/django-modern-rest) - Modern REST framework for Django with everything properly typed.

## Contributing

This project is open source and community driven. As such we encourage contributions big and small. You can contribute by doing any of the following:

1. Contribute code (e.g. improve stubs, add plugin capabilities, write tests etc) - to do so please follow the [contribution guide](./CONTRIBUTING.md).
2. Assist in code reviews and discussions in issues.
3. Identify bugs and issues and report these
4. Ask and answer questions on [StackOverflow](https://stackoverflow.com/questions/tagged/django-stubs)

You can always also reach out in gitter to discuss your contributions!
