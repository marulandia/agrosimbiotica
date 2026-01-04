from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0012_set_defaults_for_required_fields'),
    ]
    operations = [
        migrations.AlterField(
            model_name='empresaprofile',
            name='rol',
            field=models.CharField(
                max_length=100,
                choices=[
                    ("extraccion_primaria", "Extracción primaria"),
                    ("productor", "Productor"),
                    ("packing", "Packing"),
                    ("industrial_transformador", "Industrial o Transformador"),
                    ("acopio_almacenamiento", "Acopio o almacenamiento"),
                    ("logistica", "Logística"),
                    ("distribuidor", "Distribuidor"),
                    ("comercializador", "Comercializador"),
                    ("usuario_consumidor_final", "Usuario o consumidor final"),
                    ("gestor_residuos", "Gestor de residuos"),
                    ("otro", "Otro"),
                    ("mixto", "Mixto"),
                ],
                default="extraccion_primaria",
                blank=False,
                null=False,
                verbose_name="Rol principal"
            ),
        ),
        migrations.AlterField(
            model_name='empresaprofile',
            name='macrosector',
            field=models.CharField(
                max_length=100,
                choices=[
                    ("agricultura", "Agricultura, servicios agrícolas, caza, pesca y silvicultura"),
                    ("minas", "Minas, canteras y petróleo"),
                    ("industria_manufacturera", "Industria manufacturera"),
                ],
                default="agricultura",
                blank=False,
                null=False,
                verbose_name="Macrosector"
            ),
        ),
        migrations.AlterField(
            model_name='empresaprofile',
            name='sector_productivo',
            field=models.CharField(
                max_length=100,
                choices=[
                    ("agricola", "Agrícola"),
                    ("manufactura", "Manufactura"),
                    ("minas_canterias", "Minas y Canterías"),
                    ("energia_agua", "Energía y Agua"),
                    ("construccion", "Construcción"),
                    ("comercio", "Comercio"),
                    ("turismo", "Turismo"),
                    ("gastronomia", "Gastronomía"),
                    ("transporte_comunicaciones", "Transporte y comunicaciones"),
                    ("servicios_1", "Servicios 1"),
                    ("servicios_2", "Servicios 2"),
                ],
                default="agricola",
                blank=False,
                null=False,
                verbose_name="Sector productivo"
            ),
        ),
    ]
