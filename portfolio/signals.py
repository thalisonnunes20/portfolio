from django.db.models.signals import post_delete, pre_save

from .models import (
    AboutProfile,
    Certificate,
    CustomPage,
    Project,
    ProjectGalleryImage,
    TeamMember,
)

IMAGE_FIELDS = (
    (Project, 'imagem'),
    (ProjectGalleryImage, 'imagem'),
    (TeamMember, 'foto'),
    (CustomPage, 'imagem'),
    (AboutProfile, 'foto'),
    (Certificate, 'imagem'),
)


def _is_file_still_referenced(file_name: str, exclude_model=None, exclude_pk=None) -> bool:
    """Verifica se algum outro registro no banco ainda utiliza o mesmo arquivo em media/."""
    for model, field_name in IMAGE_FIELDS:
        qs = model.objects.filter(**{field_name: file_name})
        if model is exclude_model and exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        if qs.exists():
            return True
    return False


def _delete_if_unused(storage, file_name: str, exclude_model=None, exclude_pk=None) -> None:
    """Apaga o arquivo físico em media/ caso nenhum outro registro o referencie."""
    if not file_name:
        return
    if _is_file_still_referenced(file_name, exclude_model=exclude_model, exclude_pk=exclude_pk):
        return
    if storage.exists(file_name):
        storage.delete(file_name)


def _make_delete_handler(model_cls, field_name: str):
    def _on_post_delete(sender, instance, **kwargs):
        field_file = getattr(instance, field_name)
        if field_file and field_file.name:
            _delete_if_unused(
                field_file.storage,
                field_file.name,
                exclude_model=model_cls,
                exclude_pk=instance.pk,
            )

    return _on_post_delete


def _make_replace_handler(model_cls, field_name: str):
    def _on_pre_save(sender, instance, **kwargs):
        if not instance.pk:
            return
        previous = model_cls.objects.filter(pk=instance.pk).only(field_name).first()
        if previous is None:
            return
        old_file = getattr(previous, field_name)
        new_file = getattr(instance, field_name)
        old_name = old_file.name if old_file else ''
        new_name = new_file.name if new_file else ''
        if old_name and old_name != new_name:
            _delete_if_unused(
                old_file.storage,
                old_name,
                exclude_model=model_cls,
                exclude_pk=instance.pk,
            )

    return _on_pre_save


_CONNECTED = False


def connect_media_cleanup_signals() -> None:
    """Registra os handlers de remoção e substituição de imagens para todos os modelos."""
    global _CONNECTED
    if _CONNECTED:
        return
    for model_cls, field_name in IMAGE_FIELDS:
        post_delete.connect(
            _make_delete_handler(model_cls, field_name),
            sender=model_cls,
            weak=False,
        )
        pre_save.connect(
            _make_replace_handler(model_cls, field_name),
            sender=model_cls,
            weak=False,
        )
    _CONNECTED = True

