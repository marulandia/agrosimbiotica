// estructura_desplegables_accounts.js
// Solo usa los selects reales del form Django: id_macrosector, id_sectorial, etc.

let MACROSECTOR_DATA = [];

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
      // Ocultar por defecto si no es "Otro"
      if (rolSelect.value !== "Otro") {
        wrapRolOtro.style.display = "none";
      }
      rolSelect.addEventListener("change", function() {
        if (rolSelect.value === "Otro") {
          wrapRolOtro.style.display = "block";
        } else {
          wrapRolOtro.style.display = "none";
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
  async function initAll() {
    const economicoData = await safeFetchJson(window.ESTRUCTURA_ECONOMICA_JSON, "estructura_economica");
    if (!economicoData || !economicoData.macrosector_dict) {
      console.error("No se pudo cargar macrosector_dict del JSON económico");
      return;
    }
    MACROSECTOR_DATA = Object.entries(economicoData.macrosector_dict).map(([key, obj]) => ({ key, ...obj }));
    populateMacrosectors();
  }

  function populateMacrosectors() {
    resetSelect(macrosectorSelect, "Selecciona un macrosector", { disabled: false });
    MACROSECTOR_DATA.forEach(item => {
      const opt = document.createElement("option");
      opt.value = item.value;
      opt.textContent = item.label;
      macrosectorSelect.appendChild(opt);
    });
  }

  function onMacrosectorChange() {
    if (!sectorialSelect) return;
    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    if (actividadesContainer) actividadesContainer.innerHTML = "";
    if (actividadesHiddenInput) actividadesHiddenInput.value = "";
    if (codigosHiddenInput) codigosHiddenInput.value = "";

    // Buscar sectoriales para el macrosector seleccionado
    const macroObj = MACROSECTOR_DATA.find(m => m.value === macrosectorSelect.value);
    if (!macroObj) return;

    // Buscar sectoriales en el JSON económico (requiere cargarlo si no está en memoria)
    safeFetchJson(window.ESTRUCTURA_ECONOMICA_JSON, "estructura_economica").then(economicoData => {
      if (!economicoData || !economicoData.sectorial_dict) return;
      const sectoriales = Object.values(economicoData.sectorial_dict).filter(s => s.macrosector === macroObj.key);
      sectoriales.forEach(sec => {
        const opt = document.createElement("option");
        opt.value = sec.value;
        opt.textContent = sec.label;
        sectorialSelect.appendChild(opt);
      });

      // Listener para mostrar actividades al cambiar sectorial
      sectorialSelect.onchange = function() {
        if (!economicoData.actividad_dict) return;
        const actividades = Object.values(economicoData.actividad_dict)
          .filter(a => a.sectorial === sectorialSelect.value)
          .map(a => ({ code: a.value, name: a.label }));
        fillActividadesCheckboxes(actividades);
      };
    });
  }

  // Listener en macrosector real
  macrosectorSelect.addEventListener("change", onMacrosectorChange);

  // Inicializar todo
  initAll();
});

  // -----------------------------
  // 4) Económico: macrosector -> sectorial/subsectorial -> actividad + código
  // -----------------------------
  // Declaración única de selects económicos

  
  const macrosectorSelect = document.getElementById("id_macrosector");
  const sectorialSelect = document.getElementById("id_sectorial");
  const actividadesContainer = document.getElementById("actividades-checkboxes");
  const actividadesHiddenInput = document.getElementById("id_actividades_economicas");
  const codigosHiddenInput = document.getElementById("id_actividad_economica_codigos");

  // Crear subsectorial dinámico (manteniendo el nombre que ya usas)
  let subsectorialSelect = null;
  if (sectorialSelect) {
    subsectorialSelect = document.createElement("select");
    subsectorialSelect.id = "id_subsectorial";
    subsectorialSelect.name = "subsectorial";
    subsectorialSelect.className = "form-select mb-3";
    subsectorialSelect.required = false;
    subsectorialSelect.style.display = "none";
    // Insertar el select de excepción/subsectorial ANTES del sectorial
    sectorialSelect.parentNode.insertBefore(subsectorialSelect, sectorialSelect);
  }

  function setSectorialMode(macroObj) {
    if (!sectorialSelect || !subsectorialSelect || !actividadesContainer) return;
    const useNivelExtra = macrosectoresConNivelExtra.includes(macroObj.value);
    const hasSectorial = Array.isArray(macroObj.sectoriales) && macroObj.sectoriales.length > 0;
    const hasOnlyActividad = !hasSectorial && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0;

    if (useNivelExtra) {
      showSelect(subsectorialSelect);
      showSelect(sectorialSelect);
      hideCheckboxContainer();
      subsectorialSelect.required = true;
      sectorialSelect.required = true;
    } else if (hasSectorial) {
      hideSelect(subsectorialSelect);
      showSelect(sectorialSelect);
      hideCheckboxContainer();
      sectorialSelect.required = true;
      subsectorialSelect.required = false;
    } else if (hasOnlyActividad) {
      hideSelect(sectorialSelect);
      hideSelect(subsectorialSelect);
      fillActividadesCheckboxes(macroObj.actividades);
      sectorialSelect.required = false;
      subsectorialSelect.required = false;
    } else {
      // fallback: mostrar sectorial por defecto
      showSelect(sectorialSelect);
      hideSelect(subsectorialSelect);
      hideCheckboxContainer();
      sectorialSelect.required = true;
      subsectorialSelect.required = false;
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
function fillActividadesSelect(actividades) {
    const actividadesSelect = document.getElementById("id_actividades_economicas");
    if (!actividadesSelect) return;
    actividadesSelect.innerHTML = "";
    const opt = document.createElement("option");
    opt.value = "";
    opt.textContent = "Selecciona una actividad";
    opt.disabled = true;
    opt.selected = true;
    actividadesSelect.appendChild(opt);
    actividadesSelect.disabled = false;

    if (!Array.isArray(actividades) || actividades.length === 0) {
      actividadesSelect.disabled = true;
      return;
    }

    // Ordenar actividades alfabéticamente
    const sortedActividades = actividades.slice().sort((a, b) =>
      a.name.localeCompare(b.name, 'es', { sensitivity: 'base' })
    );

    sortedActividades.forEach(act => {
      const opt = document.createElement("option");
      opt.value = act.code;
      opt.textContent = `${act.name} [${act.code}]`;
      actividadesSelect.appendChild(opt);
    });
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
    const sec = (macroObj?.sectoriales || []).find((s) => s.value === sectorialValue);
    if (!sec || !Array.isArray(sec.actividades)) {
      fillActividadesCheckboxes([]);
      return;
    }
    fillActividadesCheckboxes(sec.actividades);
  }

  function onMacrosectorChange() {
    if (!macrosectorSelect || !sectorialSelect || !actividadesContainer) return;

    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    hideCheckboxContainer();
    if (actividadesHiddenInput) actividadesHiddenInput.value = "";
    if (codigosHiddenInput) codigosHiddenInput.value = "";

    if (subsectorialSelect) {
      resetSelect(subsectorialSelect, "Selecciona una excepción/subsectorial", { disabled: false });
      hideSelect(subsectorialSelect);
    }

    const macroObj = MACROSECTOR_DATA.find((m) => m.value === macrosectorSelect.value);
    if (!macroObj) return;

    setSectorialMode(macroObj);

    // Si tiene nivel extra, llenar subsectorial y sectorial
    if (macrosectoresConNivelExtra.includes(macroObj.value) && Array.isArray(macroObj.subsectoriales)) {
      resetSelect(subsectorialSelect, "Selecciona una excepción/subsectorial", { disabled: false });
      macroObj.subsectoriales.forEach((sub) => {
        const opt = document.createElement("option");
        opt.value = sub.value;
        opt.textContent = sub.label;
        subsectorialSelect.appendChild(opt);
      });
      enableSelect(subsectorialSelect);
      // sectorial se llenará al seleccionar subsectorial
      resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: true });
      hideSelect(sectorialSelect);
      return;
    }

    // Si solo tiene actividades, llenar directamente checkboxes
    if (!Array.isArray(macroObj.sectoriales) && Array.isArray(macroObj.actividades)) {
      fillActividadesCheckboxes(macroObj.actividades);
      return;
    }

    // Si tiene sectoriales, llenar el select sectorial
    if (Array.isArray(macroObj.sectoriales)) {
      resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
      macroObj.sectoriales.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.value;
        opt.textContent = s.label;
        sectorialSelect.appendChild(opt);
      });
      enableSelect(sectorialSelect);
    }
  }


  // Nueva función: llenar sectoriales desde subsectorial
  function fillSectorialesFromSubsectorial(macroObj, subValue) {
    if (!sectorialSelect || !actividadesContainer) return;

    const subObj = (macroObj.subsectoriales || []).find(s => s.value === subValue);

    // Reset
    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    hideCheckboxContainer();
    if (actividadesHiddenInput) actividadesHiddenInput.value = "";
    if (codigosHiddenInput) codigosHiddenInput.value = "";

    if (!subObj || !Array.isArray(subObj.sectoriales)) {
      resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: true });
      hideSelect(sectorialSelect);
      return;
    }

    showSelect(sectorialSelect);
    subObj.sectoriales.forEach(sec => {
      const opt = document.createElement("option");
      opt.value = sec.value;
      opt.textContent = sec.label;
      sectorialSelect.appendChild(opt);
    });

    enableSelect(sectorialSelect);
  }

  // Modificada: solo llena actividades con checkboxes
  function onSectorialChange() {
    const macroObj = MACROSECTOR_DATA.find(m => m.value === macrosectorSelect?.value);
    if (!macroObj || !sectorialSelect) return;
    fillActividadesFromSectorial(macroObj, sectorialSelect.value);
  }

  // -----------------------------
  // 5) Cargar JSONs y arrancar
  // -----------------------------
  (async function initAll() {
    // Territorio
    const territorioData = await safeFetchJson(window.ESTRUCTURA_TERRITORIAL_JSON, "TERRITORIO");
    if (territorioData) {
      territorioPairs.forEach((sel) =>
        setupTerritorialSelects(sel.region, sel.provincia, sel.comuna, territorioData)
      );
    }

    // Económico
    const economicoData = await safeFetchJson(window.ESTRUCTURA_ECONOMICA_JSON, "ECONOMICO");

    // Caso A: tu formato real (macrosector_dict)
    if (economicoData && economicoData.macrosector_dict && typeof economicoData.macrosector_dict === "object") {
      MACROSECTOR_DATA = Object.entries(economicoData.macrosector_dict).map(([key, obj]) => ({
        key,             // "A"
        value: obj.value, // "agricultura_ganaderia_silvicultura_y_pesca"
        label: obj.label  // "AGRICULTURA, GANADERÍA..."
      }));

      populateMacrosectors();

      if (uiMacrosector && macrosectorSelect) {
  uiMacrosector.addEventListener("change", () => {
    // ui_macrosector guarda "A/B/C..."
    const chosenKey = uiMacrosector.value;

    // Busca el "value" real dentro del JSON económico (si ya está cargado)
    const found = MACROSECTOR_DATA.find(m => m.key === chosenKey);

    if (found) {
      macrosectorSelect.value = found.value; // setea id_macrosector
      macrosectorSelect.dispatchEvent(new Event("change")); // dispara flujo económico
    }
  });
}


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

    if (subsectorialSelect) {
      subsectorialSelect.addEventListener("change", () => {
        const macroObj = MACROSECTOR_DATA.find(m => m.value === macrosectorSelect?.value);
        if (!macroObj) return;

        fillSectorialesFromSubsectorial(macroObj, subsectorialSelect.value);

        // Ocultar actividades hasta que elijan sectorial
        hideCheckboxContainer();
        if (actividadesHiddenInput) actividadesHiddenInput.value = "";
        if (codigosHiddenInput) codigosHiddenInput.value = "";
      });
    }

    // Estado inicial económicos
    if (sectorialSelect) resetSelect(sectorialSelect, "Selecciona un sectorial");
    hideCheckboxContainer();
    if (subsectorialSelect) hideSelect(subsectorialSelect);

    // Pre-poblar checkboxes si hay datos existentes (para edición)
    preloadExistingActividades();
  })();


