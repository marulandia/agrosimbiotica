# sectorial_schemas.py

SECTORIAL_SCHEMAS = {
    "agricultura": {
        "title": "Perfil Agrícola",
        "sections": [
            {
                "name": "Identificación Productiva",
                "fields": [
                    {"name": "tipo_cultivo", "label": "Tipo de cultivo", "type": "select", "choices": ["frutales", "hortalizas", "cereales", "leguminosas", "forrajeras", "otro"]},
                    {"name": "superficie_ha", "label": "Superficie cultivada (ha)", "type": "number"},
                    {"name": "sistema_riego", "label": "Sistema de riego", "type": "select", "choices": ["goteo", "aspersion", "gravedad", "secano", "otro"]}
                ]
            },
            {
                "name": "Infraestructura",
                "fields": [
                    {"name": "infraestructura", "label": "Infraestructura disponible", "type": "multiselect", "choices": ["bodega", "invernadero", "embalse", "packhouse", "camara_frio", "otro"]}
                ]
            }
        ]
    },
    "ganaderia": {
        "title": "Perfil Ganadero",
        "sections": [
            {
                "name": "Sistema Productivo",
                "fields": [
                    {"name": "tipo_produccion", "label": "Tipo de producción", "type": "select", "choices": ["bovino", "ovino", "caprino", "porcino", "aves", "mixto"]},
                    {"name": "numero_animales", "label": "Número total de animales", "type": "number"},
                    {"name": "sistema_manejo", "label": "Sistema de manejo", "type": "select", "choices": ["intensivo", "semi_intensivo", "extensivo"]}
                ]
            }
        ]
    },
    "caza": {
        "title": "Perfil Caza",
        "sections": [
            {
                "name": "Actividad",
                "fields": [
                    {"name": "modalidad_caza", "label": "Modalidad", "type": "select", "choices": ["deportiva", "control_poblacional", "subsistencia"]},
                    {"name": "especies_objetivo", "label": "Especies objetivo", "type": "text"}
                ]
            }
        ]
    },
    "silvicultura": {
        "title": "Perfil Silvícola",
        "sections": [
            {
                "name": "Bosque y Superficie",
                "fields": [
                    {"name": "tipo_bosque", "label": "Tipo de bosque", "type": "select", "choices": ["plantacion_forestal", "bosque_nativo", "mixto"]},
                    {"name": "superficie_total_ha", "label": "Superficie total (ha)", "type": "number"}
                ]
            },
            {
                "name": "Equipamiento",
                "fields": [
                    {"name": "equipamiento", "label": "Equipamiento disponible", "type": "multiselect", "choices": ["motosierra", "tractor", "skidder", "chipeadora", "camion"]}
                ]
            }
        ]
    },
    "pesca": {
        "title": "Perfil Pesca Extractiva",
        "sections": [
            {
                "name": "Actividad Extractiva",
                "fields": [
                    {"name": "modalidad_operacion", "label": "Modalidad de operación", "type": "select", "choices": ["embarcado", "buzo_mariscador", "recolector_orilla"]},
                    {"name": "recursos_principales", "label": "Recursos principales", "type": "multiselect", "choices": ["peces", "moluscos", "crustaceos", "algas"]},
                    {"name": "posee_embarcacion", "label": "¿Posee embarcación?", "type": "checkbox"}
                ]
            }
        ]
    },
    "acuicultura": {
        "title": "Perfil Acuicultura",
        "sections": [
            {
                "name": "Centro de Cultivo",
                "fields": [
                    {"name": "tipo_unidad", "label": "Tipo de unidad", "type": "select", "choices": ["centro_marino", "centro_lacustre", "hatchery", "RAS"]},
                    {"name": "especie_principal", "label": "Especie principal", "type": "select", "choices": ["salmonidos", "mitilidos", "ostras", "algas"]},
                    {"name": "capacidad_biomasa_ton", "label": "Capacidad instalada (ton biomasa)", "type": "number"}
                ]
            }
        ]
    }
}


def get_schema_por_sectorial(sectorial):
    return SECTORIAL_SCHEMAS.get(sectorial)
