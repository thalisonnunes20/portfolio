from django.db import migrations


def migrate_v1_to_local(apps, schema_editor):
    ProjectVersion = apps.get_model('portfolio', 'ProjectVersion')
    versions = ProjectVersion.objects.filter(project__slug='portfolio')
    for ver in versions:
        if ver.tag == 'v1.0' or 'old.tsnunes.com.br' in (ver.preview_url or ''):
            ver.is_atual = False
            ver.pasta_local = 'v1'
            ver.preview_url = ''
            ver.preview_label = '/versoes/v1/'
            ver.link_texto = 'Abrir Portfólio v1.0'
            if not ver.link_texto_en:
                ver.link_texto_en = 'Open Portfolio v1.0'
            ver.save(
                update_fields=[
                    'is_atual',
                    'pasta_local',
                    'preview_url',
                    'preview_label',
                    'link_texto',
                    'link_texto_en',
                ]
            )


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0007_aboutexperience_aboutprofile_certificate_and_more'),
    ]

    operations = [
        migrations.RunPython(migrate_v1_to_local, migrations.RunPython.noop),
    ]
