SECTORIAL_SCHEMAS = {
    "acuicultura": {
        "title": "Perfil Acuicultura",
        "sections": [
            {
                "name": "1️⃣ Identificación de la unidad acuícola",
                "key": "identificacion",
                "fields": [
                    {"name": "tipo_unidad_acuicola", "label": "Tipo de unidad acuícola", "type": "select", "choices": ["centro_marino_jaulas", "centro_lacustre", "centro_agua_dulce", "hatchery", "nursery", "RAS", "otro"]},
                    {"name": "especie_o_grupo", "label": "Especie o grupo", "type": "select", "choices": ["salmonidos", "mitilidos", "ostras_bivalvos", "algas_cultivo", "otros"]},
                    {"name": "etapa_productiva_principal", "label": "Etapa productiva principal", "type": "select", "choices": ["reproduccion", "alevinaje", "smoltificacion", "engorda", "cosecha", "mixta"]},
                    {"name": "opera_bajo_concesion", "label": "¿Opera bajo concesión?", "type": "checkbox"},
                    {"name": "observaciones_identificacion", "label": "Observaciones de identificación", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "2️⃣ Sistema de cultivo y capacidad",
                "key": "sistema",
                "fields": [
                    {"name": "sistema_cultivo", "label": "Sistema de cultivo", "type": "select", "choices": ["jaulas", "longline", "balsas", "estanques", "raceway", "RAS", "otro"]},
                    {"name": "numero_unidades", "label": "Número de unidades", "type": "number"},
                    {"name": "capacidad_instalada", "label": "Capacidad instalada", "type": "number"},
                    {"name": "unidad_capacidad", "label": "Unidad de capacidad", "type": "select", "choices": ["ton_biomasa", "ton_producto", "m3", "otro"]}
                ]
            },
            {
                "name": "3️⃣ Infraestructura y servicios",
                "key": "infraestructura",
                "fields": [
                    {"name": "infraestructura", "label": "Infraestructura", "type": "multiselect", "choices": ["ponton", "bodega_insumos", "bodega_residuos", "bodega_quimicos", "taller_mantencion", "sistema_oxigenacion", "sistema_alimentacion", "planta_hielo", "muelle_rampa", "oficinas", "sala_proceso_primario", "otro"]},
                    {"name": "energia_principal", "label": "Energía principal", "type": "select", "choices": ["red", "generador_diesel", "mixto", "otro"]},
                    {"name": "tiene_respaldo_energia", "label": "¿Tiene respaldo de energía?", "type": "checkbox"},
                    {"name": "agua_fuente_principal", "label": "Fuente principal de agua", "type": "select", "choices": ["mar", "lago", "rio", "pozo", "red_APR", "otra", "no_aplica"]},
                    {"name": "tiene_tratamiento_efluentes", "label": "¿Tiene tratamiento de efluentes?", "type": "checkbox"},
                    {"name": "tipo_tratamiento_efluentes", "label": "Tipo de tratamiento de efluentes", "type": "select", "choices": ["fisico", "biologico", "quimico", "mixto", "otro"], "conditional": {"field": "tiene_tratamiento_efluentes", "value": True}}
                ]
            },
            {
                "name": "4️⃣ Manejo sanitario e insumos críticos",
                "key": "sanitario",
                "fields": [
                    {"name": "usa_alimento", "label": "¿Usa alimento?", "type": "checkbox"},
                    {"name": "usa_antifouling", "label": "¿Usa antifouling?", "type": "checkbox"},
                    {"name": "usa_desinfectantes", "label": "¿Usa desinfectantes?", "type": "checkbox"},
                    {"name": "usa_antibioticos", "label": "¿Usa antibióticos?", "type": "checkbox"},
                    {"name": "usa_antiparasitarios", "label": "¿Usa antiparasitarios?", "type": "checkbox"},
                    {"name": "observaciones_sanitarias", "label": "Observaciones sanitarias", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "5️⃣ Operación y RRHH",
                "key": "rrhh",
                "fields": [
                    {"name": "trabajadores_permanentes", "label": "Nº trabajadores permanentes", "type": "number"},
                    {"name": "trabajadores_turno_punta", "label": "Nº trabajadores en turno punta", "type": "number"},
                    {"name": "opera_contratista", "label": "¿Opera con contratista?", "type": "checkbox"},
                    {"name": "servicios_tercerizados", "label": "Servicios tercerizados", "type": "multiselect", "choices": ["alimentacion", "mantencion_redes", "limpieza", "cosecha", "transporte", "gestion_mortalidad", "gestion_residuos", "otro"]}
                ]
            },
            {
                "name": "6️⃣ Logística y conectividad",
                "key": "logistica",
                "fields": [
                    {"name": "acceso_principal", "label": "Acceso principal", "type": "select", "choices": ["maritimo", "terrestre", "mixto"]},
                    {"name": "distancia_km_puerto_o_planta", "label": "Distancia a puerto o planta (km)", "type": "number"},
                    {"name": "transporte_principal", "label": "Transporte principal", "type": "select", "choices": ["propio", "tercerizado", "mixto"]},
                    {"name": "observaciones_logistica", "label": "Observaciones de logística", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "7️⃣ Gestión estructural de residuos",
                "key": "gestion_residuos",
                "fields": [
                    {"name": "separa_residuos", "label": "¿Separa residuos?", "type": "checkbox"},
                    {"name": "tipos_residuos_reconocidos", "label": "Tipos de residuos reconocidos", "type": "multiselect", "choices": ["mortalidad_biologica", "lodos", "plasticos", "redes_cabos", "metales_chatarra", "envases_insumos", "envases_contaminados", "aceites_lubricantes", "baterias", "otros"]},
                    {"name": "manejo_mortalidad_base", "label": "Manejo mortalidad base", "type": "select", "choices": ["gestor_autorizado", "ensilaje", "rendering", "otro", "desconocido"]},
                    {"name": "manejo_redes_base", "label": "Manejo redes base", "type": "select", "choices": ["mantencion_reutilizacion", "gestor_autorizado", "otro", "desconocido"]},
                    {"name": "manejo_envases_base", "label": "Manejo envases base", "type": "select", "choices": ["retorno_proveedor", "gestor_autorizado", "retiro_municipal", "otro", "desconocido"]},
                    {"name": "brechas_gestion_residuos", "label": "Brechas en la gestión de residuos", "type": "multiselect", "choices": ["falta_bodega_residuos", "alto_costo_transporte", "falta_gestor_local", "falta_trazabilidad", "falta_capacitacion", "otro"]}
                ]
            },
            {
                "name": "8️⃣ Interés en valorización",
                "key": "valorizacion",
                "fields": [
                    {"name": "interesado_valorizar", "label": "¿Interesado en valorizar?", "type": "checkbox"},
                    {"name": "tipos_valorizacion_interes", "label": "Tipos de valorización de interés", "type": "multiselect", "choices": ["reciclaje_redes", "reciclaje_plasticos", "valorizacion_lodos", "valorizacion_mortalidad", "metales", "otro"]},
                    {"name": "disponible_para_piloto", "label": "¿Disponible para piloto?", "type": "checkbox"}
                ]
            }
        ]
    },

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
            "silvicultura": {
                "title": "Perfil Silvicultura (A08, A09, A10)",
                "activation": {
                    "sectorial": [
                        "silvicultura_otras_actividades_forestales",
                        "extraccion_madera",
                        "recoleccion_productos_forestales_no_madera"
                    ]
                },
                "sections": [
                    {
                        "name": "1️⃣ Identificación del subsector forestal",
                        "key": "identificacion_subsector",
                        "fields": [
                            {
                                "name": "subsector_forestal",
                                "label": "Subsector forestal",
                                "type": "select",
                                "choices": [
                                    {"value": "A08_silvicultura_manejo", "label": "Silvicultura y manejo forestal (A08)"},
                                    {"value": "A09_extraccion_madera", "label": "Extracción de madera (A09)"},
                                    {"value": "A10_recoleccion_no_maderera", "label": "Recolección no maderera (A10)"}
                                ]
                            }
                        ]
                    },
                    {
                        "name": "2️⃣ Detalle productivo específico",
                        "key": "detalle_productivo",
                        "fields": [
                            # A08
                            {
                                "name": "tipo_bosque",
                                "label": "Tipo de bosque",
                                "type": "select",
                                "choices": ["plantacion_forestal", "bosque_nativo", "mixto"],
                                "conditional": {"field": "subsector_forestal", "value": "A08_silvicultura_manejo"}
                            },
                            {
                                "name": "superficie_manejo_ha",
                                "label": "Superficie en manejo (ha)",
                                "type": "number",
                                "conditional": {"field": "subsector_forestal", "value": "A08_silvicultura_manejo"}
                            },
                            {
                                "name": "plan_manejo_aprobado",
                                "label": "Plan de manejo aprobado",
                                "type": "checkbox",
                                "conditional": {"field": "subsector_forestal", "value": "A08_silvicultura_manejo"}
                            },
                            {
                                "name": "tipo_intervencion_principal",
                                "label": "Tipo de intervención principal",
                                "type": "multiselect",
                                "choices": ["plantacion", "raleo", "poda", "restauracion", "cortafuegos", "otro"],
                                "conditional": {"field": "subsector_forestal", "value": "A08_silvicultura_manejo"}
                            },
                            # A09
                            {
                                "name": "superficie_cosecha_promedio_ha",
                                "label": "Superficie cosecha promedio (ha)",
                                "type": "number",
                                "conditional": {"field": "subsector_forestal", "value": "A09_extraccion_madera"}
                            },
                            {
                                "name": "metodo_cosecha",
                                "label": "Método de cosecha",
                                "type": "select",
                                "choices": ["manual", "mecanizada", "mixta"],
                                "conditional": {"field": "subsector_forestal", "value": "A09_extraccion_madera"}
                            },
                            {
                                "name": "destino_madera",
                                "label": "Destino de la madera",
                                "type": "multiselect",
                                "choices": ["aserradero", "planta_celulosa", "biomasa", "exportacion", "otro"],
                                "conditional": {"field": "subsector_forestal", "value": "A09_extraccion_madera"}
                            },
                            {
                                "name": "equipamiento_pesado",
                                "label": "Equipamiento pesado",
                                "type": "multiselect",
                                "choices": ["skidder", "forwarder", "harvester", "grua", "camion_forestal", "otro"],
                                "conditional": {"field": "subsector_forestal", "value": "A09_extraccion_madera"}
                            },
                            # A10
                            {
                                "name": "tipo_producto_no_maderero",
                                "label": "Tipo de producto no maderero",
                                "type": "multiselect",
                                "choices": ["hongos", "frutos_silvestres", "resinas", "plantas_medicinales", "fibras_naturales", "otros"],
                                "conditional": {"field": "subsector_forestal", "value": "A10_recoleccion_no_maderera"}
                            },
                            {
                                "name": "modalidad_recoleccion",
                                "label": "Modalidad de recolección",
                                "type": "select",
                                "choices": ["manual", "semi_mecanizada", "comunitaria", "individual"],
                                "conditional": {"field": "subsector_forestal", "value": "A10_recoleccion_no_maderera"}
                            },
                            {
                                "name": "area_recoleccion_aproximada_ha",
                                "label": "Área de recolección aproximada (ha)",
                                "type": "number",
                                "conditional": {"field": "subsector_forestal", "value": "A10_recoleccion_no_maderera"}
                            },
                            {
                                "name": "temporalidad_estacional",
                                "label": "Temporalidad estacional (meses)",
                                "type": "multiselect",
                                "choices": [str(i) for i in range(1, 13)],
                                "conditional": {"field": "subsector_forestal", "value": "A10_recoleccion_no_maderera"}
                            }
                        ]
                    },
                    {
                        "name": "3️⃣ Superficie general",
                        "key": "superficie",
                        "fields": [
                            {"name": "superficie_total_ha", "label": "Superficie total (ha)", "type": "number"},
                            {"name": "regimen_tenencia", "label": "Régimen de tenencia", "type": "select", "choices": ["propietario", "arrendatario", "comunidad", "otro"]}
                        ]
                    },
                    {
                        "name": "4️⃣ Infraestructura forestal",
                        "key": "infraestructura",
                        "fields": [
                            {"name": "infraestructura_forestal", "label": "Infraestructura forestal", "type": "multiselect", "choices": ["caminos_internos", "patio_acopio", "zona_chipeo", "bodega", "vivero", "otro"]}
                        ]
                    },
                    {
                        "name": "5️⃣ Mano de obra",
                        "key": "rrhh",
                        "fields": [
                            {"name": "trabajadores_permanentes", "label": "Nº trabajadores permanentes", "type": "number"},
                            {"name": "trabajadores_temporada", "label": "Nº trabajadores en temporada", "type": "number"},
                            {"name": "servicios_tercerizados", "label": "Servicios tercerizados", "type": "multiselect", "choices": ["cosecha", "transporte", "plantacion", "otro"]}
                        ]
                    },
                    {
                        "name": "6️⃣ Gestión estructural de residuos",
                        "key": "gestion_residuos",
                        "fields": [
                            {"name": "practica_residuos_forestales", "label": "Práctica de residuos forestales", "type": "multiselect", "choices": ["deja_en_sitio", "quema_controlada", "chipeo", "acopio_biomasa", "venta_biomasa", "otro"]},
                            {"name": "residuos_no_forestales_generados", "label": "Residuos no forestales generados", "type": "multiselect", "choices": ["plasticos", "aceites", "filtros", "metales", "envases", "otros"]},
                            {"name": "destino_residuos_no_forestales", "label": "Destino residuos no forestales", "type": "select", "choices": ["gestor_autorizado", "retiro_municipal", "vertedero", "otro"]}
                        ]
                    },
                    {
                        "name": "7️⃣ Interés en valorización",
                        "key": "valorizacion",
                        "fields": [
                            {"name": "interesado_valorizar", "label": "¿Interesado en valorizar?", "type": "checkbox"},
                            {"name": "tipos_valorizacion_interes", "label": "Tipos de valorización de interés", "type": "multiselect", "choices": ["biochar", "pellets", "biomasa_energia", "compost", "otro"]}
                        ]
                    }
                ]
            },
        "title": "Perfil Ganadero (Estructural)",
        "sections": [
            {
                "name": "1️⃣ Identificación del sistema productivo",
                "key": "identificacion",
                "fields": [
                    {"name": "tipo_produccion", "label": "Tipo de producción", "type": "multiselect", "choices": ["bovino_carne", "bovino_leche", "ovino", "caprino", "porcino", "aves_postura", "aves_engorda", "mixto", "otro"]},
                    {"name": "orientacion_productiva", "label": "Orientación productiva", "type": "select", "choices": ["carne", "leche", "doble_proposito", "reproduccion", "mixto"]},
                    {"name": "pertenece_organizacion", "label": "¿Pertenece a organización?", "type": "checkbox"},
                    {"name": "tipo_organizacion", "label": "Tipo de organización", "type": "select", "choices": ["cooperativa", "asociacion_gremial", "comunidad", "independiente", "otro"], "conditional": {"field": "pertenece_organizacion", "value": True}}
                ]
            },
            {
                "name": "2️⃣ Capacidad animal estructural",
                "key": "capacidad",
                "fields": [
                    {"name": "numero_total_animales", "label": "Número total de animales", "type": "number"},
                    {"name": "numero_vacas", "label": "Número de vacas", "type": "number", "optional": True},
                    {"name": "numero_terneros", "label": "Número de terneros", "type": "number", "optional": True},
                    {"name": "numero_ovejas", "label": "Número de ovejas", "type": "number", "optional": True},
                    {"name": "numero_cerdos", "label": "Número de cerdos", "type": "number", "optional": True},
                    {"name": "numero_aves", "label": "Número de aves", "type": "number", "optional": True},
                    {"name": "otros_animales_texto", "label": "Otros animales (texto)", "type": "textarea", "optional": True},
                    {"name": "sistema_manejo", "label": "Sistema de manejo", "type": "select", "choices": ["extensivo", "semi_intensivo", "intensivo", "confinamiento", "mixto"]}
                ]
            },
            {
                "name": "3️⃣ Superficie y uso de suelo",
                "key": "superficie",
                "fields": [
                    {"name": "superficie_total_ha", "label": "Superficie total (ha)", "type": "number"},
                    {"name": "superficie_praderas_ha", "label": "Superficie de praderas (ha)", "type": "number"},
                    {"name": "superficie_corrales_m2", "label": "Superficie de corrales (m2)", "type": "number", "optional": True}
                ]
            },
            {
                "name": "4️⃣ Infraestructura pecuaria",
                "key": "infraestructura",
                "fields": [
                    {"name": "infraestructura_pecuaria", "label": "Infraestructura pecuaria", "type": "multiselect", "choices": ["corrales", "sala_ordenha", "bodega_insumos", "bodega_alimentos", "silos", "estercolera", "laguna_purines", "fosa_purines", "compostera", "bebederos_automaticos", "otro"]},
                    {"name": "tiene_sistema_manejo_estiercol", "label": "¿Tiene sistema de manejo de estiércol?", "type": "checkbox"},
                    {"name": "tipo_manejo_estiercol", "label": "Tipo de manejo de estiércol", "type": "select", "choices": ["acumulacion_en_patio", "compostaje", "aplicacion_directa_suelo", "biodigestor", "retiro_tercero", "otro"], "conditional": {"field": "tiene_sistema_manejo_estiercol", "value": True}}
                ]
            },
            {
                "name": "5️⃣ Insumos estructurales",
                "key": "insumos",
                "fields": [
                    {"name": "usa_alimentos_balanceados", "label": "¿Usa alimentos balanceados?", "type": "checkbox"},
                    {"name": "usa_suplementos", "label": "¿Usa suplementos?", "type": "checkbox"},
                    {"name": "usa_medicamentos_veterinarios", "label": "¿Usa medicamentos veterinarios?", "type": "checkbox"},
                    {"name": "usa_desinfectantes", "label": "¿Usa desinfectantes?", "type": "checkbox"},
                    {"name": "usa_combustible_maquinaria", "label": "¿Usa combustible para maquinaria?", "type": "checkbox"},
                    {"name": "usa_maquinaria_agricola", "label": "¿Usa maquinaria agrícola?", "type": "checkbox"}
                ]
            },
            {
                "name": "6️⃣ Mano de obra",
                "key": "rrhh",
                "fields": [
                    {"name": "trabajadores_permanentes", "label": "Nº trabajadores permanentes", "type": "number"},
                    {"name": "trabajadores_temporada", "label": "Nº trabajadores en temporada", "type": "number"},
                    {"name": "servicios_tercerizados", "label": "Servicios tercerizados", "type": "multiselect", "choices": ["ordenha", "inseminacion", "sanidad", "transporte_animales", "faena", "otro"]}
                ]
            },
            {
                "name": "7️⃣ Comercialización",
                "key": "comercializacion",
                "fields": [
                    {"name": "destino_producto", "label": "Destino del producto", "type": "multiselect", "choices": ["planta_faena", "planta_lactea", "intermediario", "venta_directa", "mercado_local", "exportacion", "otro"]},
                    {"name": "modalidad_venta", "label": "Modalidad de venta", "type": "select", "choices": ["contrato", "spot", "mixto"]}
                ]
            },
            {
                "name": "8️⃣ Gestión estructural de residuos (cualitativa)",
                "key": "gestion_residuos",
                "fields": [
                    {"name": "separa_residuos", "label": "¿Separa residuos?", "type": "checkbox"},
                    {"name": "tipos_residuos_reconocidos", "label": "Tipos de residuos reconocidos", "type": "multiselect", "choices": ["estiercol", "purines", "mortalidad_animal", "plasticos_silos", "envases_veterinarios", "aceites_maquinaria", "metales_chatarra", "otros"]},
                    {"name": "destino_general_residuos", "label": "Destino general de residuos", "type": "select", "choices": ["aplicacion_en_suelo", "compostaje", "biodigestor", "retiro_municipal", "gestor_autorizado", "vertedero", "quema", "desconocido", "otro"]},
                    {"name": "brechas_gestion_residuos", "label": "Brechas en la gestión de residuos", "type": "multiselect", "choices": ["falta_infraestructura", "falta_biodigestor", "alto_costo_transporte", "falta_gestor", "falta_conocimiento", "falta_espacio_acopio", "otro"]}
                ]
            },
            {
                "name": "9️⃣ Interés en valorización",
                "key": "valorizacion",
                "fields": [
                    {"name": "interesado_valorizar", "label": "¿Interesado en valorizar?", "type": "checkbox"},
                    {"name": "tipos_valorizacion_interes", "label": "Tipos de valorización de interés", "type": "multiselect", "choices": ["compostaje", "biogas", "biofertilizante", "reciclaje_plasticos", "valorizacion_mortalidad", "otro"]},
                    {"name": "disponible_para_piloto", "label": "¿Disponible para piloto?", "type": "checkbox"}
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
                "name": "1️⃣ Identificación de la actividad",
                "key": "identificacion",
                "fields": [
                    {"name": "tipo_actividad_pesca", "label": "Tipo de actividad de pesca", "type": "select", "choices": ["pesca_artesanal", "marisqueria_bentonica", "extraccion_algas", "mixta"]},
                    {"name": "modalidad_operacion", "label": "Modalidad de operación", "type": "select", "choices": ["embarcado", "buzo_mariscador", "recolector_orilla", "area_manejo_AMERB", "libre_acceso", "otro"]},
                    {"name": "pertenece_organizacion", "label": "¿Pertenece a organización?", "type": "checkbox"},
                    {"name": "tipo_organizacion", "label": "Tipo de organización", "type": "select", "choices": ["sindicato", "cooperativa", "asociacion_gremial", "comunidad_indigena", "independiente", "otro"], "conditional": {"field": "pertenece_organizacion", "value": True}}
                ]
            },
            {
                "name": "2️⃣ Recursos principales",
                "key": "recursos",
                "fields": [
                    {"name": "recursos_principales", "label": "Recursos principales", "type": "multiselect", "choices": ["peces_demercales", "peces_pelagicos", "crustaceos", "moluscos_bivalvos", "moluscos_gasteropodos", "erizos", "algas_pardas", "algas_rojas", "algas_verdes", "otros"]},
                    {"name": "especies_principales_texto", "label": "Especies principales (texto)", "type": "textarea"}
                ]
            },
            {
                "name": "3️⃣ Embarcación (si aplica)",
                "key": "embarcacion",
                "fields": [
                    {"name": "posee_embarcacion", "label": "¿Posee embarcación?", "type": "checkbox"},
                    {"name": "tipo_embarcacion", "label": "Tipo de embarcación", "type": "select", "choices": ["lancha", "bote", "chalupa", "otra"], "conditional": {"field": "posee_embarcacion", "value": True}},
                    {"name": "eslora_metros", "label": "Eslora (m)", "type": "number", "conditional": {"field": "posee_embarcacion", "value": True}},
                    {"name": "capacidad_carga_kg", "label": "Capacidad de carga (kg)", "type": "number", "conditional": {"field": "posee_embarcacion", "value": True}},
                    {"name": "motor_fuera_borda", "label": "¿Motor fuera de borda?", "type": "checkbox", "conditional": {"field": "posee_embarcacion", "value": True}},
                    {"name": "potencia_motor_hp", "label": "Potencia motor (HP)", "type": "number", "conditional": {"field": "posee_embarcacion", "value": True}},
                    {"name": "usa_generador_bordo", "label": "¿Usa generador a bordo?", "type": "checkbox", "conditional": {"field": "posee_embarcacion", "value": True}}
                ]
            },
            {
                "name": "4️⃣ Infraestructura en tierra",
                "key": "infraestructura",
                "fields": [
                    {"name": "infraestructura_tierra", "label": "Infraestructura en tierra", "type": "multiselect", "choices": ["area_procesamiento", "zona_lavado", "camara_frio", "freezer", "bodega_insumos", "bodega_producto", "generador_electrico", "rampa_desembarque", "otro"]},
                    {"name": "observaciones_infraestructura", "label": "Observaciones sobre infraestructura", "type": "textarea"}
                ]
            },
            {
                "name": "5️⃣ Logística y conectividad",
                "key": "logistica",
                "fields": [
                    {"name": "tipo_punto_operacion", "label": "Tipo de punto de operación", "type": "select", "choices": ["caleta", "muelle", "playa", "bahia", "centro_acopio", "otro"]},
                    {"name": "acceso_terrestre", "label": "Acceso terrestre", "type": "select", "choices": ["bueno", "regular", "dificil", "solo_maritimo"]},
                    {"name": "distancia_km_localidad_mas_cercana", "label": "Distancia a localidad más cercana (km)", "type": "number"}
                ]
            },
            {
                "name": "6️⃣ Mano de obra",
                "key": "rrhh",
                "fields": [
                    {"name": "trabajadores_permanentes", "label": "Nº trabajadores permanentes", "type": "number"},
                    {"name": "trabajadores_temporada", "label": "Nº trabajadores en temporada", "type": "number"}
                ]
            },
            {
                "name": "7️⃣ Comercialización",
                "key": "comercializacion",
                "fields": [
                    {"name": "destino_producto", "label": "Destino del producto", "type": "multiselect", "choices": ["venta_directa_local", "intermediario", "planta_proceso", "restaurantes", "mercado_local", "exportacion", "autoconsumo", "otro"]},
                    {"name": "forma_producto", "label": "Forma del producto", "type": "multiselect", "choices": ["fresco_entero", "eviscerado", "fileteado", "desconchado", "deshidratado", "salado", "congelado", "otro"]}
                ]
            },
            {
                "name": "8️⃣ Gestión estructural de residuos (cualitativa)",
                "key": "gestion_residuos",
                "fields": [
                    {"name": "separa_residuos", "label": "¿Separa residuos?", "type": "checkbox"},
                    {"name": "tipos_residuos_generados", "label": "Tipos de residuos generados", "type": "multiselect", "choices": ["organicos_pescado", "conchas", "algas_descartadas", "plasticos_envases", "redes_cabos", "aceites_lubricantes", "baterias_pilas", "metales_chatarra", "otros"]},
                    {"name": "dispone_residuos_en", "label": "Destino de residuos", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "vertimiento_mar", "reutilizacion", "desconocido", "otro"]},
                    {"name": "brechas_gestion_residuos", "label": "Brechas en la gestión de residuos", "type": "multiselect", "choices": ["falta_infraestructura", "falta_retiro", "alto_costo_transporte", "falta_gestor", "falta_conocimiento", "falta_espacio_acopio", "otro"]}
                ]
            },
            {
                "name": "9️⃣ Interés en valorización",
                "key": "valorizacion",
                "fields": [
                    {"name": "interesado_valorizar", "label": "¿Interesado en valorizar?", "type": "checkbox"},
                    {"name": "tipo_valorizacion_interes", "label": "Tipo de valorización de interés", "type": "multiselect", "choices": ["harina_pescado", "compostaje", "bioestimulantes_algas", "quitosano", "alimentacion_animal", "biogas", "reciclaje_plastico", "reciclaje_redes", "otro"]},
                    {"name": "disponible_para_piloto", "label": "¿Disponible para piloto?", "type": "checkbox"}
                ]
            }
        ]
    },
}


# Mapeo de valores de sectorial (estructura_economica.json) → clave en SECTORIAL_SCHEMAS
SECTORIAL_TO_SCHEMA = {
    # Agricultura
    "cultivo_plantas_no_perennes": "agricultura",
    "cultivo_plantas_perennes": "agricultura",
    "propagacion_plantas": "agricultura",
    # Para A05, devolver ambos perfiles: agricultura y ganadería
    "cultivo_productos_agricolas_con_ganaderia": ["agricultura", "ganaderia"],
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


# =============================
# CAMPANA_SCHEMAS: formularios de campaña anual/ciclo por sectorial base
# =============================
CAMPANA_SCHEMAS = {
    "agricultura": {
        "title": "Campaña Agrícola Anual",
        "sections": [
            {
                "name": "1️⃣ Identificación de la campaña",
                "key": "identificacion",
                "fields": [
                    {"name": "anio", "label": "Año de campaña", "type": "number"},
                    {"name": "temporada_nombre", "label": "Nombre de temporada (opcional)", "type": "text", "optional": True},
                    {"name": "observaciones", "label": "Observaciones", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "2️⃣ Producción anual por cultivo",
                "key": "produccion_cultivos",
                "type": "table",
                "fields": [
                    {"name": "cultivo", "label": "Cultivo", "type": "text"},
                    {"name": "superficie_ha", "label": "Superficie (ha)", "type": "number"},
                    {"name": "produccion_kg", "label": "Producción (kg)", "type": "number"},
                    {"name": "destino_principal", "label": "Destino principal", "type": "select", "choices": ["fresco", "industria", "mixto", "autoconsumo", "otro"]}
                ]
            },
            {
                "name": "3️⃣ Temporalidad",
                "key": "temporalidad",
                "fields": [
                    {"name": "meses_operacion", "label": "Meses de operación", "type": "multiselect", "choices": [1,2,3,4,5,6,7,8,9,10,11,12]},
                    {"name": "meses_punta", "label": "Meses de punta", "type": "multiselect", "choices": [1,2,3,4,5,6,7,8,9,10,11,12]},
                    {"name": "frecuencia_cosecha", "label": "Frecuencia de cosecha", "type": "select", "choices": ["diaria", "semanal", "quincenal", "mensual", "por_evento"]},
                    {"name": "ventana_max_acopio_organicos_dias", "label": "Ventana máx. acopio orgánicos (días)", "type": "number"},
                    {"name": "ventana_max_acopio_inorganicos_dias", "label": "Ventana máx. acopio inorgánicos (días)", "type": "number"}
                ]
            },
            {
                "name": "4️⃣ Insumos/consumos anuales",
                "key": "insumos",
                "fields": [
                    {"name": "diesel_litros_anual", "label": "Diésel (L/año)", "type": "number"},
                    {"name": "bencina_litros_anual", "label": "Bencina (L/año)", "type": "number"},
                    {"name": "electricidad_kwh_anual", "label": "Electricidad (kWh/año)", "type": "number", "optional": True},
                    {"name": "agua_riego_m3_anual", "label": "Agua de riego (m³/año)", "type": "number", "optional": True},
                    {"name": "fertilizantes_kg_anual", "label": "Fertilizantes (kg/año)", "type": "number"},
                    {"name": "fitosanitarios_litros_anual", "label": "Fitosanitarios (L/año)", "type": "number"},
                    {"name": "cal_enmiendas_kg_anual", "label": "Cal/enmiendas (kg/año)", "type": "number", "optional": True}
                ]
            },
            {
                "name": "5️⃣ Residuos cuantificados",
                "key": "residuos",
                "fields": [
                    {"name": "residuo_poda_rastrojo_kg", "label": "Poda y rastrojo (kg/año)", "type": "number"},
                    {"name": "residuo_descartes_cosecha_kg", "label": "Descartes de cosecha (kg/año)", "type": "number"},
                    {"name": "residuo_organico_proceso_kg", "label": "Orgánico de proceso (kg/año)", "type": "number", "optional": True},
                    {"name": "residuo_jardin_poda_kg", "label": "Jardín/poda ornamental (kg/año)", "type": "number", "optional": True},
                    {"name": "residuo_plasticos_agricolas_kg", "label": "Plásticos agrícolas (kg/año)", "type": "number"},
                    {"name": "residuo_envases_embalajes_kg", "label": "Envases y embalajes (kg/año)", "type": "number"},
                    {"name": "residuo_madera_pallets_kg", "label": "Madera/pallets (kg/año)", "type": "number", "optional": True},
                    {"name": "residuo_metales_chatarra_kg", "label": "Metales/chatarra (kg/año)", "type": "number", "optional": True},
                    {"name": "residuo_envases_contaminados_kg", "label": "Envases contaminados (kg/año)", "type": "number"},
                    {"name": "residuo_aceites_usados_litros", "label": "Aceites usados (L/año)", "type": "number"},
                    {"name": "residuo_baterias_unidades", "label": "Baterías (unidades/año)", "type": "number"},
                    {"name": "residuo_otro_peligroso_texto", "label": "Otro peligroso (descripción)", "type": "textarea", "optional": True},
                    {"name": "residuo_otro_peligroso_cantidad", "label": "Cantidad otro peligroso", "type": "number", "optional": True},
                    {"name": "residuo_otro_peligroso_unidad", "label": "Unidad otro peligroso", "type": "select", "choices": ["kg", "L", "unidades"], "optional": True}
                ]
            },
            {
                "name": "6️⃣ Destino actual por flujo",
                "key": "destinos",
                "fields": [
                    {"name": "destino_poda_rastrojo", "label": "Destino poda/rastrojo", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_descartes_cosecha", "label": "Destino descartes de cosecha", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_organico_proceso", "label": "Destino orgánico de proceso", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_plasticos_agricolas", "label": "Destino plásticos agrícolas", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_envases_embalajes", "label": "Destino envases/embalajes", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_envases_contaminados", "label": "Destino envases contaminados", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_aceites_usados", "label": "Destino aceites usados", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]},
                    {"name": "destino_baterias", "label": "Destino baterías", "type": "select", "choices": ["retiro_municipal", "gestor_autorizado", "vertedero", "relleno_sanitario", "quema", "entierro", "compostaje", "reutilizacion_en_predio", "venta", "almacenamiento", "desconocido", "otro"]}
                ]
            },
            {
                "name": "7️⃣ Logística y acondicionamiento",
                "key": "logistica",
                "fields": [
                    {"name": "tiene_area_acopio", "label": "¿Tiene área de acopio?", "type": "checkbox"},
                    {"name": "tipo_area_acopio", "label": "Tipo de área de acopio", "type": "select", "choices": ["techada", "intemperie", "contenedor", "otro"]},
                    {"name": "segregacion_en_origen", "label": "¿Segregación en origen?", "type": "checkbox"},
                    {"name": "envasado_disponible", "label": "Envasado disponible", "type": "multiselect", "choices": ["sacos", "bins", "maxisacos", "contenedor", "otro"]},
                    {"name": "carga_disponible", "label": "Carga disponible", "type": "select", "choices": ["manual", "maquinaria", "mixto"]},
                    {"name": "observaciones_logistica", "label": "Observaciones de logística", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "8️⃣ Oferta valorizable",
                "key": "oferta",
                "fields": [
                    {"name": "interesado_publicar_oferta", "label": "¿Interesado en publicar oferta?", "type": "checkbox"},
                    {"name": "flujos_ofertables", "label": "Flujos ofertables", "type": "multiselect", "choices": ["poda_rastrojo", "descartes_cosecha", "organico_proceso", "plasticos_agricolas", "envases_embalajes", "madera_pallets", "metales_chatarra", "otro"]},
                    {"name": "volumen_ofertable_total_kg", "label": "Volumen ofertable total (kg)", "type": "number"},
                    {"name": "meses_disponibilidad_oferta", "label": "Meses de disponibilidad de oferta", "type": "multiselect", "choices": [1,2,3,4,5,6,7,8,9,10,11,12]},
                    {"name": "condiciones_oferta", "label": "Condiciones de la oferta", "type": "textarea", "optional": True}
                ]
            },
            {
                "name": "9️⃣ Costos (anual)",
                "key": "costos",
                "fields": [
                    {"name": "costo_gestion_residuos_clp_anual", "label": "Costo gestión residuos (CLP/año)", "type": "number"},
                    {"name": "costo_transporte_residuos_clp_anual", "label": "Costo transporte residuos (CLP/año)", "type": "number"},
                    {"name": "multas_sanciones_clp_anual", "label": "Multas/sanciones (CLP/año)", "type": "number", "optional": True}
                ]
            }
        ]
    },
    # Otros schemas sectoriales se agregarán aquí...
}

def get_schema_por_sectorial(sectorial):
    schema_key = SECTORIAL_TO_SCHEMA.get(sectorial, sectorial)
    # Si el mapeo es una lista, devolver ambos perfiles (para A05)
    if isinstance(schema_key, list):
        return [SECTORIAL_SCHEMAS[k] for k in schema_key if k in SECTORIAL_SCHEMAS]
    return SECTORIAL_SCHEMAS.get(schema_key)
