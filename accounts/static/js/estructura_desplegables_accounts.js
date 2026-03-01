// estructura_desplegables_accounts.js
// Maneja desplegables cascada: macrosector -> sectorial -> actividades
// y desplegables territoriales: region -> provincia -> comuna

let MACROSECTOR_DATA = [];
let SECTORIAL_BY_MACRO = {};
let ACTIVIDADES_BY_SECTORIAL = {};

// =============================================
// HELPERS
// =============================================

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

// =============================================
// MAIN
// =============================================

document.addEventListener("DOMContentLoaded", () => {

  // --- Rol: mostrar/ocultar campo "Otro" ---
  const rolSelect = document.getElementById("id_rol") || document.querySelector("select[name='rol']");
  const wrapRolOtro = document.getElementById("wrap-rol-otro");
  if (rolSelect && wrapRolOtro) {
    if (rolSelect.value !== "otro") wrapRolOtro.style.display = "none";
    rolSelect.addEventListener("change", function () {
      wrapRolOtro.style.display = (rolSelect.value === "otro") ? "block" : "none";
    });
  }

  // --- Declarar selects y contenedores ANTES de usarlos ---
  const macrosectorSelect = document.getElementById("id_macrosector");
  const sectorialSelect = document.getElementById("id_sectorial");
  const actividadesContainer = document.getElementById("actividades-checkboxes");
  const actividadesHiddenInput = document.getElementById("id_actividades_economicas");
  const codigosHiddenInput = document.getElementById("id_actividad_economica_codigos");
  const macrosectorHidden = document.querySelector("input[name='macrosector'][type='hidden']");
  const sectorialHidden = document.querySelector("input[name='sectorial'][type='hidden']");

  // --- Sincronizar selects con campos ocultos ---
  if (sectorialSelect && sectorialHidden) {
    sectorialHidden.value = sectorialSelect.value || "";
    sectorialSelect.addEventListener("change", function () {
      sectorialHidden.value = sectorialSelect.value || "";
    });
  }

  const form = document.querySelector("form");
  if (form) {
    form.addEventListener("submit", function () {
      if (macrosectorSelect && macrosectorHidden) {
        macrosectorHidden.value = macrosectorSelect.value || "";
      }
      if (sectorialSelect && sectorialHidden) {
        sectorialHidden.value = sectorialSelect.value || "";
      }
      if (actividadesHiddenInput && !actividadesHiddenInput.value) {
        actividadesHiddenInput.value = "[]";
      }
      if (codigosHiddenInput && !codigosHiddenInput.value) {
        codigosHiddenInput.value = "[]";
      }
    });
  }

  if (!macrosectorSelect) {
    // Sin select de macrosector, no hay logica economica que ejecutar
    return;
  }

  // =============================================
  // TERRITORIAL: Region -> Provincia -> Comuna
  // =============================================

  const regionSelect = document.getElementById("id_region");
  const provinciaSelect = document.getElementById("id_provincia");
  const comunaSelect = document.getElementById("id_comuna");
  let territorialData = null; // Cache para evitar doble fetch

  function populateRegiones(data) {
    resetSelect(regionSelect, "Selecciona una region", { disabled: false });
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

  async function initTerritorial() {
    if (!regionSelect || !provinciaSelect || !comunaSelect || !window.ESTRUCTURA_TERRITORIAL_JSON) return;
    if (territorialData) return; // Ya cargado

    territorialData = await safeFetchJson(window.ESTRUCTURA_TERRITORIAL_JSON, "estructura_territorial");
    if (!territorialData) return;

    populateRegiones(territorialData);

    // Preseleccionar en modo edicion
    const regionValue = regionSelect.dataset.initial || regionSelect.value;
    if (regionValue) {
      regionSelect.value = regionValue;
      populateProvincias(territorialData, regionValue);
      provinciaSelect.disabled = false;

      const provinciaValue = provinciaSelect.dataset.initial || provinciaSelect.value;
      if (provinciaValue) {
        provinciaSelect.value = provinciaValue;
        populateComunas(territorialData, regionValue, provinciaValue);
        comunaSelect.disabled = false;

        const comunaValue = comunaSelect.dataset.initial || comunaSelect.value;
        if (comunaValue) {
          comunaSelect.value = comunaValue;
        }
      }
    }

    regionSelect.addEventListener("change", function () {
      populateProvincias(territorialData, regionSelect.value);
      provinciaSelect.value = "";
      comunaSelect.value = "";
      provinciaSelect.disabled = false;
      comunaSelect.disabled = true;
    });
    provinciaSelect.addEventListener("change", function () {
      populateComunas(territorialData, regionSelect.value, provinciaSelect.value);
      comunaSelect.value = "";
      comunaSelect.disabled = false;
    });
  }

  // =============================================
  // ECONOMICO: Macrosector -> Sectorial -> Actividades
  // =============================================

  function setSectorialMode(macroObj) {
    if (!sectorialSelect || !actividadesContainer) return;

    const hasSectorial = (SECTORIAL_BY_MACRO[macroObj.key] || []).length > 0;
    const hasOnlyActividad = !hasSectorial && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0;

    if (hasSectorial) {
      sectorialSelect.required = true;
      hideCheckboxContainer();
    } else if (hasOnlyActividad) {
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

      checkbox.addEventListener("change", updateHiddenActividades);
    });

    showCheckboxContainer();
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

  function preloadExistingActividades() {
    if (!actividadesHiddenInput || !codigosHiddenInput) return;
    try {
      const existingCodigos = codigosHiddenInput.value ? JSON.parse(codigosHiddenInput.value) : [];
      if (existingCodigos.length > 0) {
        window.EXISTING_ACTIVIDADES_CODIGOS = existingCodigos;
      }
    } catch (e) {
      // No hay actividades previas
    }
  }

  function markExistingCheckboxes() {
    if (!window.EXISTING_ACTIVIDADES_CODIGOS || !actividadesContainer) return;
    setTimeout(() => {
      window.EXISTING_ACTIVIDADES_CODIGOS.forEach(codigo => {
        const checkbox = document.getElementById(`actividad_${codigo}`);
        if (checkbox) checkbox.checked = true;
      });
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

    const sectoriales = SECTORIAL_BY_MACRO[macroObj.key] || [];

    if (sectoriales.length === 0 && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0) {
      fillActividadesCheckboxes(macroObj.actividades);
      resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: true });
      return;
    }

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

  // =============================================
  // INICIALIZACION
  // =============================================

  (async function initAll() {
    // 1. Cargar datos territoriales (una sola vez)
    await initTerritorial();

    // 2. Preseleccionar rol si existe
    const rolSelectEl = document.getElementById("id_rol");
    if (rolSelectEl && rolSelectEl.value) {
      // Rol ya preseleccionado por Django
    }

    // 3. Cargar datos economicos
    const economicoData = await safeFetchJson(window.ESTRUCTURA_ECONOMICA_JSON, "ECONOMICO");

    // Indexar sectoriales por macro (A/B/C...)
    SECTORIAL_BY_MACRO = {};
    if (economicoData && economicoData.sectorial_dict && typeof economicoData.sectorial_dict === "object") {
      SECTORIAL_BY_MACRO = Object.entries(economicoData.sectorial_dict).reduce((acc, [code, s]) => {
        const macroKey = s.macrosector;
        if (!acc[macroKey]) acc[macroKey] = [];
        acc[macroKey].push({ code, value: s.value, label: s.label });
        return acc;
      }, {});

      Object.values(SECTORIAL_BY_MACRO).forEach(arr =>
        arr.sort((a, b) => a.label.localeCompare(b.label, "es", { sensitivity: "base" }))
      );
    }

    // Indexar actividades por sectorial
    ACTIVIDADES_BY_SECTORIAL = {};
    if (economicoData && economicoData.actividad_dict && typeof economicoData.actividad_dict === "object") {
      ACTIVIDADES_BY_SECTORIAL = Object.entries(economicoData.actividad_dict).reduce((acc, [code, a]) => {
        const sectorialCode = a.sectorial;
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

    // Poblar macrosectores
    if (economicoData && economicoData.macrosector_dict && typeof economicoData.macrosector_dict === "object") {
      MACROSECTOR_DATA = Object.entries(economicoData.macrosector_dict).map(([key, obj]) => ({
        key,
        value: obj.value,
        label: obj.label
      }));
      populateMacrosectors();
    } else if (economicoData && Array.isArray(economicoData.macrosectors)) {
      MACROSECTOR_DATA = economicoData.macrosectors;
      populateMacrosectors();
    } else {
      console.error("[ECONOMICO] JSON invalido o sin 'macrosector_dict'/'macrosectors'");
    }

    // Listeners economicos
    if (macrosectorSelect) {
      macrosectorSelect.addEventListener("change", () => {
        onMacrosectorChange();
        hideCheckboxContainer();
        if (actividadesHiddenInput) actividadesHiddenInput.value = "";
        if (codigosHiddenInput) codigosHiddenInput.value = "";
      });
    }
    if (sectorialSelect) {
      sectorialSelect.addEventListener("change", onSectorialChange);
    }

    // Estado inicial
    if (sectorialSelect) resetSelect(sectorialSelect, "Selecciona un sectorial");
    hideCheckboxContainer();
    preloadExistingActividades();

    // Preseleccion en modo edicion
    if (macrosectorSelect && macrosectorHidden && macrosectorHidden.value) {
      macrosectorSelect.value = macrosectorHidden.value;
      onMacrosectorChange();
    }
    if (sectorialSelect && sectorialHidden && sectorialHidden.value) {
      sectorialSelect.value = sectorialHidden.value;
      onSectorialChange();
    }
  })();
});
