// estructura_desplegables_accounts.js

let MACROSECTOR_DATA = [];
let SECTORIAL_BY_MACRO = {};
let ACTIVIDADES_BY_SECTORIAL = {};

// Helpers
function resetSelect(selectEl, placeholder, { disabled = true } = {}) {
  if (!selectEl) return;
  selectEl.innerHTML = "";
  const opt = document.createElement("option");
  opt.value = "";
  opt.textContent = placeholder;
  opt.disabled = true;
  opt.selected = true;
  selectEl.appendChild(opt);
  selectEl.disabled = disabled;
  selectEl.style.display = "";
}

async function safeFetchJson(url, label) {
  if (!url) {
    console.error("No URL para fetch de ", label);
    return null;
  }
  try {
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    return await resp.json();
  } catch (e) {
    console.error(`Error cargando ${label}:`, e);
    return null;
  }
}

document.addEventListener("DOMContentLoaded", () => {

  // Mostrar/ocultar campo Otro rol según selección
  const rolSelect = document.getElementById("id_rol") || document.querySelector("select[name='rol']");
  const wrapRolOtro = document.getElementById("wrap-rol-otro");
  if (rolSelect && wrapRolOtro) {
    if (rolSelect.value !== "otro") wrapRolOtro.style.display = "none";
    rolSelect.addEventListener("change", function () {
      wrapRolOtro.style.display = (rolSelect.value === "otro") ? "block" : "none";
    });
  }

  // --- Sincronizar selects visibles con campos ocultos antes de submit ---
  const form = document.querySelector("form");
  const macrosectorHidden = document.querySelector("input[name='macrosector'][type='hidden']");
  const sectorialHidden = document.querySelector("input[name='sectorial'][type='hidden']");
  if (form) {
    form.addEventListener("submit", function (e) {
      // Copiar valores seleccionados a los campos ocultos
      if (macrosectorSelect && macrosectorHidden) {
        macrosectorHidden.value = macrosectorSelect.value || "";
      }
      if (sectorialSelect && sectorialHidden) {
        sectorialHidden.value = sectorialSelect.value || "";
      }
      // Asegurar que los campos de actividades sean JSON válidos
      if (actividadesHiddenInput && !actividadesHiddenInput.value) {
        actividadesHiddenInput.value = "[]";
      }
      if (codigosHiddenInput && !codigosHiddenInput.value) {
        codigosHiddenInput.value = "[]";
      }
    });
  }

  // --- Declarar selects y contenedores ---
  const macrosectorSelect = document.getElementById("id_macrosector");
  const sectorialSelect = document.getElementById("id_sectorial");
  const actividadesContainer = document.getElementById("actividades-checkboxes");
  const actividadesHiddenInput = document.getElementById("id_actividades_economicas");
  const codigosHiddenInput = document.getElementById("id_actividad_economica_codigos");

  if (!macrosectorSelect) {
    console.error("No se encontró el select #id_macrosector en el DOM");
    return;
  }

  // --- Cargar JSON económico y poblar macrosectores ---

  // --- TERRITORIAL: Región, Provincia, Comuna ---
  const regionSelect = document.getElementById("id_region");
  const provinciaSelect = document.getElementById("id_provincia");
  const comunaSelect = document.getElementById("id_comuna");

  function populateRegiones(data) {
    resetSelect(regionSelect, "Selecciona una región", { disabled: false });
    data.regiones.forEach(region => {
      const opt = document.createElement("option");
      opt.value = region.codigo;
      opt.textContent = region.nombre;
      regionSelect.appendChild(opt);
    });
    provinciaSelect.disabled = true;
    comunaSelect.disabled = true;
  }
  function populateProvincias(data, regionCodigo) {
    resetSelect(provinciaSelect, "Selecciona una provincia", { disabled: false });
    const region = data.regiones.find(r => r.codigo === regionCodigo);
    if (!region) return;
    region.provincias.forEach(prov => {
      const opt = document.createElement("option");
      opt.value = prov.codigo;
      opt.textContent = prov.nombre;
      provinciaSelect.appendChild(opt);
    });
    comunaSelect.disabled = true;
  }
  function populateComunas(data, regionCodigo, provinciaCodigo) {
    resetSelect(comunaSelect, "Selecciona una comuna", { disabled: false });
    const region = data.regiones.find(r => r.codigo === regionCodigo);
    if (!region) return;
    const provincia = region.provincias.find(p => p.codigo === provinciaCodigo);
    if (!provincia) return;
    provincia.comunas.forEach(com => {
      const opt = document.createElement("option");
      opt.value = com.codigo;
      opt.textContent = com.nombre;
      comunaSelect.appendChild(opt);
    });
  }
  if (regionSelect && provinciaSelect && comunaSelect && window.ESTRUCTURA_TERRITORIAL_JSON) {
    safeFetchJson(window.ESTRUCTURA_TERRITORIAL_JSON, "estructura_territorial").then(data => {
      if (!data) return;
      populateRegiones(data);

      // --- Preselección en modo edición ---
      // Leer valores actuales de los selects (ya puestos por Django)
      const regionValue = regionSelect.value;
      const provinciaValue = provinciaSelect.value;
      const comunaValue = comunaSelect.value;

      if (regionValue) {
        regionSelect.value = regionValue;
        populateProvincias(data, regionValue);
        provinciaSelect.disabled = false;
        if (provinciaValue) {
          provinciaSelect.value = provinciaValue;
          populateComunas(data, regionValue, provinciaValue);
          comunaSelect.disabled = false;
          if (comunaValue) {
            comunaSelect.value = comunaValue;
          }
        }
      }

      regionSelect.addEventListener("change", function () {
        populateProvincias(data, regionSelect.value);
        provinciaSelect.value = "";
        comunaSelect.value = "";
        provinciaSelect.disabled = false;
        comunaSelect.disabled = true;
      });
      provinciaSelect.addEventListener("change", function () {
        populateComunas(data, regionSelect.value, provinciaSelect.value);
        comunaSelect.value = "";
        comunaSelect.disabled = false;
      });
    });
  }


  // -----------------------------
  // 4) Económico: macrosector -> sectorial/ -> actividad + código
  // -----------------------------
  // Declaración única de selects económicos



  function setSectorialMode(macroObj) {
    if (!sectorialSelect || !actividadesContainer) return;

    const hasSectorial = (SECTORIAL_BY_MACRO[macroObj.key] || []).length > 0;
    const hasOnlyActividad = !hasSectorial && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0;

    if (hasSectorial) {
      // Mostrar sectorial y esperar selección para poblar actividades
      sectorialSelect.required = true;
      // No llenamos nada aún; onMacrosectorChange poblará sectoriales
      hideCheckboxContainer();
    } else if (hasOnlyActividad) {
      // No hay sectorial: actividades directas
      sectorialSelect.required = false;
      fillActividadesCheckboxes(macroObj.actividades);
    } else {
      sectorialSelect.required = true;
      hideCheckboxContainer();
    }
  }

  function hideCheckboxContainer() {
    if (actividadesContainer) {
      actividadesContainer.style.display = "none";
      actividadesContainer.innerHTML = "";
    }
  }

  function showCheckboxContainer() {
    if (actividadesContainer) {
      actividadesContainer.style.display = "block";
    }
  }

  function fillActividadesCheckboxes(actividades) {
    if (!actividadesContainer) return;

    actividadesContainer.innerHTML = "";

    if (!Array.isArray(actividades) || actividades.length === 0) {
      hideCheckboxContainer();
      return;
    }

    // Ordenar actividades alfabéticamente
    const sortedActividades = actividades.slice().sort((a, b) =>
      a.name.localeCompare(b.name, 'es', { sensitivity: 'base' })
    );

    sortedActividades.forEach(act => {
      const div = document.createElement("div");
      div.className = "form-check mb-2";

      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.className = "form-check-input actividad-checkbox";
      checkbox.id = `actividad_${act.code}`;
      checkbox.value = act.name;
      checkbox.dataset.code = act.code;

      const label = document.createElement("label");
      label.className = "form-check-label";
      label.htmlFor = `actividad_${act.code}`;
      label.textContent = `${act.name} [${act.code}]`;

      div.appendChild(checkbox);
      div.appendChild(label);
      actividadesContainer.appendChild(div);

      // Listener para actualizar hidden inputs
      checkbox.addEventListener("change", updateHiddenActividades);
    });

    showCheckboxContainer();

    // Marcar checkboxes existentes si estamos en modo edición
    markExistingCheckboxes();
  }


  function updateHiddenActividades() {
    if (!actividadesContainer || !actividadesHiddenInput || !codigosHiddenInput) return;

    const checkedBoxes = actividadesContainer.querySelectorAll(".actividad-checkbox:checked");
    const nombres = [];
    const codigos = [];

    checkedBoxes.forEach(cb => {
      nombres.push(cb.value);
      codigos.push(cb.dataset.code);
    });

    actividadesHiddenInput.value = JSON.stringify(nombres);
    codigosHiddenInput.value = JSON.stringify(codigos);
  }

  // Pre-cargar actividades existentes para edición
  function preloadExistingActividades() {
    if (!actividadesHiddenInput || !codigosHiddenInput) return;

    try {
      const existingActividades = actividadesHiddenInput.value ? JSON.parse(actividadesHiddenInput.value) : [];
      const existingCodigos = codigosHiddenInput.value ? JSON.parse(codigosHiddenInput.value) : [];

      if (existingActividades.length > 0 && existingCodigos.length > 0) {
        // Guardar para uso posterior cuando se generen los checkboxes
        window.EXISTING_ACTIVIDADES_CODIGOS = existingCodigos;
      }
    } catch (e) {
      console.log("No hay actividades previas o error parseando:", e);
    }
  }

  // Marcar checkboxes existentes después de generarlos
  function markExistingCheckboxes() {
    if (!window.EXISTING_ACTIVIDADES_CODIGOS || !actividadesContainer) return;

    setTimeout(() => {
      window.EXISTING_ACTIVIDADES_CODIGOS.forEach(codigo => {
        const checkbox = document.getElementById(`actividad_${codigo}`);
        if (checkbox) {
          checkbox.checked = true;
        }
      });
      // Actualizar hidden inputs
      updateHiddenActividades();
    }, 100);
  }

  function populateMacrosectors() {
    if (!macrosectorSelect) return;
    resetSelect(macrosectorSelect, "Selecciona un macrosector", { disabled: false });

    MACROSECTOR_DATA.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m.value;
      opt.textContent = m.label;
      macrosectorSelect.appendChild(opt);
    });
  }

  function fillActividadesFromSectorial(macroObj, sectorialValue) {
    const sectoriales = SECTORIAL_BY_MACRO[macroObj.key] || [];
    const secObj = sectoriales.find(s => s.value === sectorialValue);

    if (!secObj) {
      fillActividadesCheckboxes([]);
      return;
    }

    const actividades = ACTIVIDADES_BY_SECTORIAL[secObj.code] || [];
    fillActividadesCheckboxes(actividades);
  }




  function onMacrosectorChange() {
    if (!macrosectorSelect || !sectorialSelect || !actividadesContainer) return;

    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    hideCheckboxContainer();
    if (actividadesHiddenInput) actividadesHiddenInput.value = "";
    if (codigosHiddenInput) codigosHiddenInput.value = "";

    const macroObj = MACROSECTOR_DATA.find((m) => m.value === macrosectorSelect.value);
    if (!macroObj) return;

    setSectorialMode(macroObj);

    // Si solo tiene actividades, llenar directamente checkboxes
    // sectoriales del macro seleccionado
    const sectoriales = SECTORIAL_BY_MACRO[macroObj.key] || [];

    // Si no hay sectoriales y el macro trae actividades directas (raro en tu JSON), carga actividades y deshabilita sectorial
    if (sectoriales.length === 0 && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0) {
      fillActividadesCheckboxes(macroObj.actividades);
      resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: true });
      return;
    }

    // Poblar select sectorial
    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });

    sectoriales.forEach((s) => {
      const opt = document.createElement("option");
      opt.value = s.value;
      opt.textContent = s.label;
      sectorialSelect.appendChild(opt);
    });

    sectorialSelect.disabled = sectoriales.length === 0;

  }

  function onSectorialChange() {
    const macroObj = MACROSECTOR_DATA.find(m => m.value === macrosectorSelect?.value);
    if (!macroObj || !sectorialSelect) return;
    fillActividadesFromSectorial(macroObj, sectorialSelect.value);
  }


  // -----------------------------
  // 5) Cargar JSONs y arrancar
  // -----------------------------
  (async function initAll() {
    // --- NUEVO: Preselección de región, provincia, comuna y rol en edición ---
    // 1. Preseleccionar región, provincia, comuna si existen valores
    const regionHidden = document.querySelector("#id_region");
    const provinciaHidden = document.querySelector("#id_provincia");
    const comunaHidden = document.querySelector("#id_comuna");
    if (regionSelect && regionHidden && regionHidden.value) {
      regionSelect.value = regionHidden.value;
      // Disparar cambio para poblar provincias
      if (typeof window.ESTRUCTURA_TERRITORIAL_JSON !== 'undefined') {
        safeFetchJson(window.ESTRUCTURA_TERRITORIAL_JSON, "estructura_territorial").then(data => {
          if (!data) return;
          populateProvincias(data, regionSelect.value);
          if (provinciaSelect && provinciaHidden && provinciaHidden.value) {
            provinciaSelect.value = provinciaHidden.value;
            populateComunas(data, regionSelect.value, provinciaSelect.value);
            if (comunaSelect && comunaHidden && comunaHidden.value) {
              comunaSelect.value = comunaHidden.value;
            }
          }
        });
      }
    }

    // 2. Preseleccionar rol principal y secundario si existen
    const rolSelectEl = document.getElementById("id_rol");
    const rolHidden = document.querySelector("#id_rol");
    if (rolSelectEl && rolHidden && rolHidden.value) {
      rolSelectEl.value = rolHidden.value;
    }
    const rolSecundarioSelectEl = document.getElementById("id_rol_secundario");
    const rolSecundarioHidden = document.querySelector("#id_rol_secundario");
    if (rolSecundarioSelectEl && rolSecundarioHidden && rolSecundarioHidden.value) {
      rolSecundarioSelectEl.value = rolSecundarioHidden.value;
    }

    // Económico
    const economicoData = await safeFetchJson(window.ESTRUCTURA_ECONOMICA_JSON, "ECONOMICO");

    // Indexar sectoriales por macro (A/B/C...)
    SECTORIAL_BY_MACRO = {};
    if (economicoData && economicoData.sectorial_dict && typeof economicoData.sectorial_dict === "object") {
      SECTORIAL_BY_MACRO = Object.entries(economicoData.sectorial_dict).reduce((acc, [code, s]) => {
        const macroKey = s.macrosector; // "A", "B", ...
        if (!acc[macroKey]) acc[macroKey] = [];
        acc[macroKey].push({ code, value: s.value, label: s.label });
        return acc;
      }, {});

      // ordenar por label
      Object.values(SECTORIAL_BY_MACRO).forEach(arr =>
        arr.sort((a, b) => a.label.localeCompare(b.label, "es", { sensitivity: "base" }))
      );
    }

    // Indexar actividades por sectorial (ej: "B01")
    ACTIVIDADES_BY_SECTORIAL = {};
    if (economicoData && economicoData.actividad_dict && typeof economicoData.actividad_dict === "object") {
      ACTIVIDADES_BY_SECTORIAL = Object.entries(economicoData.actividad_dict).reduce((acc, [code, a]) => {
        const sectorialCode = a.sectorial; // ej: "B01"
        if (!sectorialCode) return acc;

        if (!acc[sectorialCode]) acc[sectorialCode] = [];

        acc[sectorialCode].push({
          code,
          name: a.name || a.label || a.nombre || code
        });

        return acc;
      }, {});

      Object.values(ACTIVIDADES_BY_SECTORIAL).forEach(arr =>
        arr.sort((x, y) => x.name.localeCompare(y.name, "es", { sensitivity: "base" }))
      );
    }

    // Caso A: tu formato real (macrosector_dict)
    if (economicoData && economicoData.macrosector_dict && typeof economicoData.macrosector_dict === "object") {
      MACROSECTOR_DATA = Object.entries(economicoData.macrosector_dict).map(([key, obj]) => ({
        key,             // "A"
        value: obj.value, // "agricultura_ganaderia_silvicultura_y_pesca"
        label: obj.label  // "AGRICULTURA, GANADERÍA..."
      }));

      populateMacrosectors();


      // Caso B: formato antiguo (si algún día lo usas)
    } else if (economicoData && Array.isArray(economicoData.macrosectors)) {
      MACROSECTOR_DATA = economicoData.macrosectors;
      populateMacrosectors();

    } else {
      console.error("[ECONOMICO] JSON inválido o sin 'macrosector_dict'/'macrosectors'");
    }

    // Listeners económicos (solo si existen los elementos)
    if (macrosectorSelect) {
      macrosectorSelect.addEventListener("change", () => {
        onMacrosectorChange();
        // al cambiar macro, limpiar actividades
        hideCheckboxContainer();
        if (actividadesHiddenInput) actividadesHiddenInput.value = "";
        if (codigosHiddenInput) codigosHiddenInput.value = "";
      });
    }

    if (sectorialSelect) {
      sectorialSelect.addEventListener("change", () => {
        onSectorialChange();
      });
    }


    // Estado inicial económicos
    if (sectorialSelect) resetSelect(sectorialSelect, "Selecciona un sectorial");
    hideCheckboxContainer();

    // Pre-poblar checkboxes si hay datos existentes (para edición)
    preloadExistingActividades();

    // --- NUEVO: Preselección de macrosector, sectorial y actividades en edición ---
    // 1. Preseleccionar macrosector si hay valor oculto
    if (macrosectorSelect && macrosectorHidden && macrosectorHidden.value) {
      macrosectorSelect.value = macrosectorHidden.value;
      // Disparar cambio para poblar sectorial y actividades
      onMacrosectorChange();
    }

    // 2. Preseleccionar sectorial si hay valor oculto (después de poblar macrosector)
    if (sectorialSelect && sectorialHidden && sectorialHidden.value) {
      sectorialSelect.value = sectorialHidden.value;
      // Disparar cambio para poblar actividades
      onSectorialChange();
    }

    // 3. Las actividades se marcan automáticamente por markExistingCheckboxes()

  })();
});

