// estructura_desplegables_accounts.js
// Controla TODO en crear_usuario:
// - Card empresa (persona jurídica) + required/disabled
// - Territorio (región/provincia/comuna) para usuario y empresa
// - Económico (macrosector -> sectorial/subsectorial -> actividad + código)
// - Roles secundarios (si rol principal === "mixto")

// Mantiene nombres usados: MACROSECTOR_DATA, macrosectoresConSubsectorial,
// macrosectorSelect, sectorialSelect, actividadSelect, actividadCodigoInput, subsectorialSelect

let MACROSECTOR_DATA = [];

// Macrosectores que tienen 4 niveles (subsectorial/excepción)
const macrosectoresConNivelExtra = [
  "comercio",
  "transporte_almacenamiento_y_comunicaciones",
  "transporte_almacenamiento_comunicaciones"
];

document.addEventListener("DOMContentLoaded", () => {
  // -----------------------------
  // Poblar macrosector visible desde macrosector_dict
  const uiMacrosector = document.getElementById("ui_macrosector");
  function populateMacrosectorSelect() {
    if (!uiMacrosector || !window.MACROSECTOR_DICT) return;
    resetSelect(uiMacrosector, "Selecciona un macrosector", { disabled: false });
    Object.entries(window.MACROSECTOR_DICT).forEach(([key, obj]) => {
      const opt = document.createElement("option");
      opt.value = key;
      opt.textContent = obj.label;
      uiMacrosector.appendChild(opt);
    });
  }
  populateMacrosectorSelect();
  // --- Empresa: datos de contacto ---
  const contactoCheckbox = document.getElementById("empresa_contacto_mismo");
  const contactoCampos = document.getElementById("empresaContactoCampos");
  const contactoInputs = contactoCampos ? Array.from(contactoCampos.querySelectorAll("input")) : [];

  // Obtén los datos del usuario
  function getUserContactData() {
    return {
      nombre: document.getElementById("id_nombre")?.value || "",
      apellido: document.getElementById("id_apellido")?.value || "",
      email: document.getElementById("id_email")?.value || "",
      telefono: document.getElementById("id_telefono")?.value || ""
    };
  }

  function setEmpresaContactoVisible(hide) {
    if (!contactoCampos) return;
    contactoCampos.style.display = hide ? "none" : "";
    contactoInputs.forEach((el) => {
      el.required = !hide;
      if (hide) el.value = "";
    });
    // Si se oculta y el checkbox está marcado, copiar datos usuario
    if (hide && contactoCheckbox.checked) {
      const userData = getUserContactData();
      document.getElementById("id_empresa_contacto_nombre").value = userData.nombre;
      document.getElementById("id_empresa_contacto_apellido").value = userData.apellido;
      document.getElementById("id_empresa_contacto_email").value = userData.email;
      document.getElementById("id_empresa_contacto_telefono").value = userData.telefono;
    }
  }

  if (contactoCheckbox) {
    contactoCheckbox.addEventListener("change", function () {
      setEmpresaContactoVisible(this.checked);
    });
    // Estado inicial: campos visibles, solo se ocultan si el checkbox está marcado
    setEmpresaContactoVisible(contactoCheckbox.checked);
  }

  // Si el usuario cambia sus datos, actualiza los campos de contacto si el checkbox está marcado
  ["id_nombre", "id_apellido", "id_email", "id_telefono"].forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.addEventListener("input", function () {
        if (contactoCheckbox && contactoCheckbox.checked) {
          setEmpresaContactoVisible(true);
        }
      });
    }
  });
  // --- Mostrar campo texto si rol principal es 'otro' ---
  const rolPrincipalSelect2 = document.getElementById("id_rol");
  const rolOtroBlock = document.getElementById("rol_otro_block");
  if (rolPrincipalSelect2 && rolOtroBlock) {
    function updateRolOtroVisibility() {
      rolOtroBlock.style.display = rolPrincipalSelect2.value === "otro" ? "" : "none";
    }
    rolPrincipalSelect2.addEventListener("change", updateRolOtroVisibility);
    updateRolOtroVisibility();
  }
  // -----------------------------
  // Helpers generales
  // -----------------------------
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

  function enableSelect(selectEl) {
    if (selectEl) selectEl.disabled = false;
  }

  function hideSelect(selectEl) {
    if (selectEl) selectEl.style.display = "none";
  }

  function showSelect(selectEl) {
    if (selectEl) selectEl.style.display = "";
  }

  async function safeFetchJson(url, label) {
    if (!url) {
      console.error(`[${label}] URL no definida`);
      return null;
    }
    try {
      const r = await fetch(url, { cache: "no-store" });
      if (!r.ok) throw new Error(`HTTP ${r.status} (${url})`);
      return await r.json();
    } catch (e) {
      console.error(`[${label}] Error cargando JSON:`, e);
      return null;
    }
  }

  // -----------------------------
  // 1) Card empresa: show/hide + required/disabled
  // -----------------------------
  const tipoUsuario = document.getElementById("tipo_usuario");
  const empresaCard = document.getElementById("empresaCard");

  const empresaFields = empresaCard
    ? Array.from(empresaCard.querySelectorAll("input, select, textarea"))
    : [];

  function setEmpresaEnabled(enabled) {
    if (!empresaCard) return;

    empresaCard.style.display = enabled ? "" : "none";

    empresaFields.forEach((el) => {
      el.disabled = !enabled;

      // Campos empresa que deben ser obligatorios cuando es jurídica
      if (
        el.id === "id_empresa" ||
        el.id === "id_rol" ||
        el.id === "id_macrosector" ||
        el.id === "id_sectorial" ||
        el.id === "id_actividad_economica" ||
        el.id === "id_region_empresa" ||
        el.id === "id_provincia_empresa" ||
        el.id === "id_comuna_empresa" ||
        el.id === "id_calle_numero_empresa"
      ) {
        el.required = enabled;
      }

      // si se deshabilita, limpiar valores
      if (!enabled) {
        if (el.type === "checkbox" || el.type === "radio") el.checked = false;
        else el.value = "";
      }
    });
  }

  if (tipoUsuario && empresaCard) {
    tipoUsuario.addEventListener("change", function () {
      setEmpresaEnabled(this.value === "juridica");
    });

    // estado inicial
    setEmpresaEnabled(tipoUsuario.value === "juridica");
  }

  // -----------------------------
  // 2) Roles secundarios (solo si rol principal === "mixto")
  // -----------------------------
  const rolPrincipalSelect = document.getElementById("id_rol");
  const rolesSecundariosBlock = document.getElementById("rolesSecundariosBlock");


  function updateRolesSecundariosVisibility() {
    if (!rolPrincipalSelect || !rolesSecundariosBlock) return;

    const show = rolPrincipalSelect.value === "mixto";
    rolesSecundariosBlock.style.display = show ? "" : "none";

    // Ocultar 'mixto' y 'otro' en los checkboxes secundarios si el principal es mixto
    rolesSecundariosBlock
      .querySelectorAll('input[type="checkbox"]')
      .forEach((cb) => {
        if (show && (cb.value === "mixto" || cb.value === "otro")) {
          cb.parentElement.style.display = "none";
          cb.checked = false;
        } else {
          cb.parentElement.style.display = "";
        }
        if (!show) cb.checked = false;
      });
  }

  if (rolPrincipalSelect && rolesSecundariosBlock) {
    rolPrincipalSelect.addEventListener("change", updateRolesSecundariosVisibility);
    updateRolesSecundariosVisibility();
  }

  // -----------------------------
  // 3) Territorio: usuario y empresa
  // -----------------------------
  const territorioPairs = [
    { region: "id_region", provincia: "id_provincia", comuna: "id_comuna" },
    { region: "id_region_empresa", provincia: "id_provincia_empresa", comuna: "id_comuna_empresa" },
  ];

  function setupTerritorialSelects(regionId, provinciaId, comunaId, data) {
    const regionSelect = document.getElementById(regionId);
    const provinciaSelect = document.getElementById(provinciaId);
    const comunaSelect = document.getElementById(comunaId);

    if (!regionSelect || !provinciaSelect || !comunaSelect) return;

    resetSelect(regionSelect, "Seleccione una región", { disabled: false });
    resetSelect(provinciaSelect, "Seleccione una provincia");
    resetSelect(comunaSelect, "Seleccione una comuna");

    const regiones = (data && Array.isArray(data.regiones)) ? data.regiones : [];

    // Tu JSON territorial real: { regiones:[{ codigo, nombre, provincias:[{ codigo, nombre, comunas:[{codigo,nombre}]}]}] }
    regiones.forEach((r) => {
      const opt = document.createElement("option");
      // guardamos nombre (simple para backend)
      opt.value = r.nombre;
      opt.textContent = r.nombre;
      regionSelect.appendChild(opt);
    });

    regionSelect.addEventListener("change", () => {
      resetSelect(provinciaSelect, "Seleccione una provincia", { disabled: false });
      resetSelect(comunaSelect, "Seleccione una comuna");

      const regionObj = regiones.find((rr) => rr.nombre === regionSelect.value);
      if (!regionObj || !Array.isArray(regionObj.provincias)) return;

      regionObj.provincias.forEach((p) => {
        const opt = document.createElement("option");
        opt.value = p.nombre;
        opt.textContent = p.nombre;
        provinciaSelect.appendChild(opt);
      });
    });

    provinciaSelect.addEventListener("change", () => {
      resetSelect(comunaSelect, "Seleccione una comuna", { disabled: false });

      const regionObj = regiones.find((rr) => rr.nombre === regionSelect.value);
      if (!regionObj || !Array.isArray(regionObj.provincias)) return;

      const provObj = regionObj.provincias.find((pp) => pp.nombre === provinciaSelect.value);
      if (!provObj || !Array.isArray(provObj.comunas)) return;

      provObj.comunas.forEach((c) => {
        const opt = document.createElement("option");
        opt.value = c.nombre;
        opt.textContent = c.nombre;
        comunaSelect.appendChild(opt);
      });
    });
  }

  // -----------------------------
  // 4) Económico: macrosector -> sectorial/subsectorial -> actividad + código
  // -----------------------------
  const macrosectorSelect = document.getElementById("id_macrosector");
  const sectorialSelect = document.getElementById("id_sectorial");
  const actividadesContainer = document.getElementById("actividades_checkboxes_container");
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
    if (!actividadesContainer) return;

    const sec = (macroObj?.sectoriales || []).find((s) => s.value === sectorialValue);
    if (!sec || !Array.isArray(sec.actividades)) {
      hideCheckboxContainer();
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
    if (!macroObj || !sectorialSelect || !actividadesContainer) return;

    hideCheckboxContainer();
    if (actividadesHiddenInput) actividadesHiddenInput.value = "";
    if (codigosHiddenInput) codigosHiddenInput.value = "";

    // Caso nivel extra (COMERCIO / TRANSPORTE): actividades dependen de subsectorial + sectorial
    if (macrosectoresConNivelExtra.includes(macroObj.value)) {
      const subValue = subsectorialSelect?.value;
      const subObj = (macroObj.subsectoriales || []).find(s => s.value === subValue);
      const secObj = (subObj?.sectoriales || []).find(s => s.value === sectorialSelect.value);

      if (!secObj || !Array.isArray(secObj.actividades)) return;

      fillActividadesCheckboxes(secObj.actividades);
      return;
    }

    // Caso normal (3 niveles): actividades dependen de macroObj.sectoriales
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
});
