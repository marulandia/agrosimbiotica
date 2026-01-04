from django.db import migrations

def set_defaults_for_empresa_profile(apps, schema_editor):
    EmpresaProfile = apps.get_model('accounts', 'EmpresaProfile')
    for obj in EmpresaProfile.objects.all():
        if not obj.rol:
            obj.rol = 'extraccion_primaria'
        if not obj.macrosector:
            obj.macrosector = 'agricultura'
        if not obj.sector_productivo:
            obj.sector_productivo = 'agricola'
        obj.save()

class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0011_alter_empresaprofile_actividad_economica_and_more'),
    ]
    operations = [
        migrations.RunPython(set_defaults_for_empresa_profile),
    ]
