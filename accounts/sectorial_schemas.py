# sectorial_schemas.py

SECTORIAL_SCHEMAS = {
    "agricultura": {
        "title": "Perfil Agrícola",
        "sections": [
            {
                "name": "A) Identificación productiva",
                "key": "identificacion",
                "fields": [
                    {"name": "tipo_agricultura", "label": "Tipo de agricultura", "type": "select", "choices": ["tradicional", "tecnificada", "organica", "agroecologica", "mixta"]},
                    {"name": "orientacion_productiva", "label": "Orientación productiva", "type": "multiselect", "choices": ["fresco", "industria", "semillas_plantines", "forraje", "mixta"]},
                    {"name": "principal_rubro", "label": "Principal rubro", "type": "select", "choices": ["fruticultura", "horticultura", "cereales", "leguminosas", "forrajeras", "mixto", "otro"]},
                    {"name": "cultivos_principales_texto", "label": "Cultivos principales (texto)", "type": "textarea"}
                ]
            },
            {
                "name": "B) Superficie y unidades productivas",
                "key": "superficie",
                "fields": [
                    {"name": "superficie_total_ha", "label": "Superficie total (ha)", "type": "number"},
                    {"name": "superficie_agricola_ha", "label": "Superficie agrícola (ha)", "type": "number"},
                    {"name": "superficie_invernadero_m2", "label": "Superficie invernadero (m2)", "type": "number", "optional": True},
                    {"name": "numero_unidades_productivas", "label": "Nº unidades productivas", "type": "number", "optional": True}
                ]
            },
            {
                "name": "C) Sistema productivo",
                "key": "sistema",
                "fields": [
                    {"name": "sistema_produccion", "label": "Sistema de producción", "type": "select", "choices": ["campo_abierto", "invernadero", "tunnel", "mixto"]},
                    {"name": "manejo_suelo", "label": "Manejo de suelo", "type": "multiselect", "choices": ["labranza_convencional", "labranza_minima", "siembra_directa", "mulch_plastico", "cobertura_vegetal", "otro"]},
                    {"name": "usa_mecanizacion", "label": "¿Usa mecanización?", "type": "checkbox"},
                    {"name": "nivel_tecnificacion", "label": "Nivel de tecnificación", "type": "select", "choices": ["bajo", "medio", "alto"]}
                ]
            },
            {
                "name": "D) Agua y riego",
                "key": "riego",
                "fields": [
                    {"name": "tiene_riego", "label": "¿Tiene riego?", "type": "checkbox"},
                    {"name": "tipo_riego", "label": "Tipo de riego", "type": "select", "choices": ["goteo", "aspersion", "gravedad", "microaspersion", "otro"], "conditional": {"field": "tiene_riego", "value": True}},
                    {"name": "fuente_agua", "label": "Fuente de agua", "type": "select", "choices": ["canal", "pozo", "apr", "red", "otra"]},
                    {"name": "infraestructura_riego", "label": "Infraestructura de riego", "type": "multiselect", "choices": ["tranque", "estanque", "bomba", "filtro", "cabezal_riego", "otro"]}
                ]
            },
            {
                "name": "E) Infraestructura productiva",
                "key": "infraestructura",
                "fields": [
                    {"name": "infraestructura_productiva", "label": "Infraestructura productiva", "type": "multiselect", "choices": ["bodega_insumos", "bodega_producto", "zona_lavado", "area_seleccion_embalaje", "packhouse", "camara_frio", "freezer", "compostera", "otro"]},
                    {"name": "tiene_area_acopio_residuos", "label": "¿Tiene área de acopio de residuos?", "type": "checkbox"},
                    {"name": "tipo_area_acopio_residuos", "label": "Tipo de área de acopio de residuos", "type": "select", "choices": ["techada", "intemperie", "contenedor", "otro"], "conditional": {"field": "tiene_area_acopio_residuos", "value": True}}
                ]
            },
            {
                "name": "F) Insumos estructurales",
                "key": "insumos",
                "fields": [
                    {"name": "usa_fertilizantes", "label": "¿Usa fertilizantes?", "type": "checkbox"},
                    {"name": "usa_fitosanitarios", "label": "¿Usa fitosanitarios?", "type": "checkbox"},
                    {"name": "usa_plasticos_agricolas", "label": "¿Usa plásticos agrícolas?", "type": "checkbox"},
                    {"name": "usa_envases_embalajes", "label": "¿Usa envases y embalajes?", "type": "checkbox"},
                    {"name": "usa_maquinaria", "label": "¿Usa maquinaria?", "type": "checkbox"},
                    {"name": "observaciones_insumos", "label": "Observaciones sobre insumos", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "G) Mano de obra",
                "key": "rrhh",
                "fields": [
                    {"name": "trabajadores_permanentes", "label": "Nº trabajadores permanentes", "type": "number"},
                    {"name": "trabajadores_temporada_punta", "label": "Nº trabajadores en temporada alta", "type": "number"},
                    {"name": "servicios_tercerizados", "label": "Servicios tercerizados", "type": "multiselect", "choices": ["cosecha", "fumigacion", "mantencion_riego", "transporte", "packing", "otro"]}
                ]
            },
            {
                "name": "H) Comercialización",
                "key": "comercializacion",
                "fields": [
                    {"name": "destino_producto", "label": "Destino del producto", "type": "multiselect", "choices": ["feria_local", "intermediario", "agroindustria", "retail", "exportacion", "autoconsumo", "otro"]},
                    {"name": "modalidad_venta", "label": "Modalidad de venta", "type": "select", "choices": ["contrato", "spot", "mixto"]},
                    {"name": "principal_punto_salida", "label": "Principal punto de salida", "type": "select", "choices": ["predio", "centro_acopio", "mercado", "planta", "otro"], "optional": True}
                ]
            },
            {
                "name": "I) Gestión de residuos",
                "key": "gestion_residuos",
                "fields": [
                    {"name": "separa_residuos", "label": "¿Separa residuos?", "type": "checkbox"},
                    {"name": "tipos_residuos_reconocidos", "label": "Tipos de residuos reconocidos", "type": "multiselect", "choices": ["organicos_poda_rastrojo", "descartes_cosecha", "plasticos_agricolas", "envases_embalajes", "envases_contaminados", "aceites_lubricantes", "metales_chatarra", "otros"]},
                    {"name": "destino_actual_general", "label": "Destino actual general", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "reutilizacion_en_predio", "compostaje", "desconocido", "otro"]},
                    {"name": "brechas_gestion_residuos", "label": "Brechas en la gestión de residuos", "type": "multiselect", "choices": ["falta_infraestructura", "falta_retiro", "alto_costo_transporte", "falta_gestor", "falta_conocimiento", "falta_espacio_acopio", "otro"]}
                ]
            },
            {
                "name": "J) Interés en valorización",
                "key": "valorizacion",
                "fields": [
                    {"name": "interesado_valorizar", "label": "¿Interesado en valorizar?", "type": "checkbox"},
                    {"name": "tipos_valorizacion_interes", "label": "Tipos de valorización de interés", "type": "multiselect", "choices": ["compostaje", "biogas", "alimentacion_animal", "biochar", "mulch_cobertura", "reciclaje_plasticos", "otro"]},
                    {"name": "disponible_para_piloto", "label": "¿Disponible para piloto?", "type": "checkbox"}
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


# Mapeo de valores de sectorial (estructura_economica.json) → clave en SECTORIAL_SCHEMAS
SECTORIAL_TO_SCHEMA = {
    # Agricultura
    "cultivo_plantas_no_perennes": "agricultura",
    "cultivo_plantas_perennes": "agricultura",
    "propagacion_plantas": "agricultura",
    "cultivo_productos_agricolas_con_ganaderia": "agricultura",
    "apoyo_agricultura_ganaderia_poscosecha": "agricultura",
    # Ganadería
    "ganaderia": "ganaderia",
    # Caza
    "caza_servicios_conexas": "caza",
    # Silvicultura
    "silvicultura_otras_actividades_forestales": "silvicultura",
    "extraccion_madera": "silvicultura",
    "recoleccion_productos_forestales_no_madera": "silvicultura",
    "servicios_apoyo_silvicultura": "silvicultura",
    # Pesca
    "pesca": "pesca",
    # Acuicultura
    "acuicultura": "acuicultura",
}


def get_schema_por_sectorial(sectorial):
    schema_key = SECTORIAL_TO_SCHEMA.get(sectorial, sectorial)
    return SECTORIAL_SCHEMAS.get(schema_key)
