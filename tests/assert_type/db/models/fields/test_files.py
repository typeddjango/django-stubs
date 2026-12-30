from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any, assert_type

from django.core.files.base import ContentFile, File
from django.core.files.storage import Storage
from django.db import models
from django.db.models.fields.files import FieldFile, FileDescriptor, ImageFieldFile, ImageFileDescriptor

if TYPE_CHECKING:
    from collections.abc import Iterable


class MyModel(models.Model):
    file = models.FileField()
    image = models.ImageField()

    null_file = models.FileField(null=True)
    null_image = models.ImageField(null=True)


instance = MyModel()
# `FileDescriptor.__get__` always returns a `FieldFile`, even for a NULL value,
# which is wrapped as `FieldFile(instance, field, name=None)`.
assert_type(instance.file, FieldFile[str])
assert_type(instance.image, ImageFieldFile[str])
assert_type(instance.null_file, FieldFile[str | None])
assert_type(instance.null_image, ImageFieldFile[str | None])


def name_follows_the_field_nullability() -> None:
    # An empty non-nullable field reads `""` from the database, only a nullable one can read `None`.
    assert_type(instance.file.name, str)
    assert_type(instance.image.name, str)
    assert_type(instance.null_file.name, str | None)
    assert_type(instance.null_image.name, str | None)
    with instance.file.open() as file:
        assert_type(file, FieldFile[str])


def bare_annotations_accept_any_file_field(file: FieldFile, image: ImageFieldFile, files: Iterable[FieldFile]) -> None:
    assert_type(file.name, str | None)
    assert_type(image.name, str | None)

    bare_annotations_accept_any_file_field(instance.file, instance.image, [instance.file, instance.null_image])
    bare_annotations_accept_any_file_field(instance.null_file, instance.null_image, [])


def named_field_file_rejects_a_nullable_field(file: FieldFile[str]) -> None:
    named_field_file_rejects_a_nullable_field(instance.file)
    named_field_file_rejects_a_nullable_field(instance.null_file)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-argument-type]


def assignment_takes_a_name_or_a_file(path: Path) -> None:
    # Attribute access wraps a `str` name, `None` or a `File` in `attr_class`.
    # Any other value would be read back as it is.
    instance.file = "documents/report.pdf"
    instance.file = ContentFile(b"data", name="report.pdf")
    instance.file = instance.null_file
    instance.image = File(path.open("rb"))
    instance.null_file = None
    instance.null_image = None
    instance.file = None  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-assignment]
    instance.file = path  # type: ignore[assignment]  # pyright: ignore[reportAttributeAccessIssue]  # pyrefly: ignore[bad-argument-type]  # ty: ignore[invalid-assignment]


def custom_attr_class_is_the_read_type() -> None:
    class CustomFieldFile(FieldFile): ...

    class CustomImageFieldFile(ImageFieldFile): ...

    class CustomFileField(models.FileField):
        attr_class = CustomFieldFile

    class CustomImageField(models.ImageField):
        attr_class = CustomImageFieldFile

    class WithCustomFiles(models.Model):
        doc = CustomFileField()
        null_doc = CustomFileField(null=True)
        pic = CustomImageField()

    instance = WithCustomFiles()
    # pyrefly and ty give an unannotated `attr_class` the base class's annotation:
    # https://github.com/pyrefly-org/pyrefly/issues/6128
    assert_type(instance.doc, CustomFieldFile)  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(instance.null_doc, CustomFieldFile)  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]
    assert_type(instance.pic, CustomImageFieldFile)  # pyrefly: ignore[assert-type]  # ty: ignore[type-assertion-failure]


def annotated_attr_class_is_the_read_type() -> None:
    # Narrowing the mutable `attr_class` is an incompatible override in pyright, pyrefly and ty.
    class CustomFieldFile(FieldFile): ...

    class CustomImageFieldFile(ImageFieldFile): ...

    class CustomFileField(models.FileField):
        attr_class: type[CustomFieldFile] = CustomFieldFile  # pyright: ignore[reportIncompatibleVariableOverride]  # pyrefly: ignore[bad-override-mutable-attribute]  # ty: ignore[incompatible-mutable-override]

    class CustomImageField(models.ImageField):
        attr_class: type[CustomImageFieldFile] = CustomImageFieldFile  # pyright: ignore[reportIncompatibleVariableOverride]  # pyrefly: ignore[bad-override-mutable-attribute]  # ty: ignore[incompatible-mutable-override]

    class CustomPathFileField(models.FileField[Any, Path]):
        attr_class: type[CustomFieldFile] = CustomFieldFile  # pyright: ignore[reportIncompatibleVariableOverride]  # pyrefly: ignore[bad-override-mutable-attribute]  # ty: ignore[incompatible-mutable-override]

    class WithCustomFiles(models.Model):
        doc = CustomFileField()
        null_doc = CustomFileField(null=True)
        pic = CustomImageField()
        path = CustomPathFileField()

    instance = WithCustomFiles()
    assert_type(instance.doc, CustomFieldFile)
    assert_type(instance.null_doc, CustomFieldFile)
    assert_type(instance.pic, CustomImageFieldFile)
    assert_type(instance.path, CustomFieldFile)


def image_field_accepts_file_field_kwargs() -> None:
    # ImageField forwards `upload_to`/`storage` to FileField at runtime, so both must type-check.
    class WithKwargs(models.Model):
        avatar = models.ImageField(upload_to="avatars/")
        cover = models.ImageField(upload_to="covers/", storage=Storage())

    instance = WithKwargs()
    assert_type(instance.avatar, ImageFieldFile[str])
    assert_type(instance.cover, ImageFieldFile[str])


def file_and_image_class_access_returns_specific_descriptor() -> None:
    # Class-level access returns the field's own descriptor, not a generic `_FieldDescriptor`.
    class WithFiles(models.Model):
        doc = models.FileField()
        pic = models.ImageField()

    assert_type(WithFiles.doc, FileDescriptor)
    assert_type(WithFiles.pic, ImageFileDescriptor)


def upload_path(instance: MyModel, filename: str) -> str:
    return f"uploads/{instance.pk}/{filename}"


def no_args() -> str:
    return "uploads/"


class WithUploadTo(models.Model):
    file = models.FileField(upload_to=upload_path)
    image = models.ImageField(upload_to=upload_path)
    # Django calls `upload_to(instance, filename)`
    wrong = models.FileField(upload_to=no_args)  # type: ignore[call-overload]  # pyright: ignore[reportArgumentType]  # pyrefly: ignore[no-matching-overload]  # ty: ignore[invalid-argument-type]


def file_field_get_type_is_the_stored_name(flag: bool) -> None:
    # `values()` and aggregates return the stored name, only attribute access wraps it in a `FieldFile`.
    assert_type(models.FileField(), models.FileField[str | File[bytes] | File[str], str])
    assert_type(models.FileField(null=True), models.FileField[str | File[bytes] | File[str] | None, str | None])
    assert_type(models.ImageField(null=True), models.ImageField[str | File[bytes] | File[str] | None, str | None])
    models.FileField(null=flag)  # type: ignore[deprecated]  # pyright: ignore[reportDeprecated]  # pyrefly: ignore[deprecated]  # ty: ignore[deprecated]
    models.ImageField(null=flag)  # type: ignore[deprecated]  # pyright: ignore[reportDeprecated]  # pyrefly: ignore[deprecated]  # ty: ignore[deprecated]
