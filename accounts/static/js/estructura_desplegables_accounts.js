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
  const actividadSelect = document.getElementById("id_actividad_economica");
  const actividadCodigoInput = document.getElementById("id_actividad_economica_codigo");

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
    if (!sectorialSelect || !subsectorialSelect || !actividadSelect) return;
    const useNivelExtra = macrosectoresConNivelExtra.includes(macroObj.value);
    const hasSectorial = Array.isArray(macroObj.sectoriales) && macroObj.sectoriales.length > 0;
    const hasOnlyActividad = !hasSectorial && Array.isArray(macroObj.actividades) && macroObj.actividades.length > 0;

    if (useNivelExtra) {
      showSelect(subsectorialSelect);
      showSelect(sectorialSelect);
      hideSelect(actividadSelect);
      subsectorialSelect.required = true;
      sectorialSelect.required = true;
      actividadSelect.required = false;
    } else if (hasSectorial) {
      hideSelect(subsectorialSelect);
      showSelect(sectorialSelect);
      hideSelect(actividadSelect);
      sectorialSelect.required = true;
      subsectorialSelect.required = false;
      actividadSelect.required = false;
    } else if (hasOnlyActividad) {
      hideSelect(sectorialSelect);
      hideSelect(subsectorialSelect);
      showSelect(actividadSelect);
      actividadSelect.required = true;
      sectorialSelect.required = false;
      subsectorialSelect.required = false;
    } else {
      // fallback: mostrar sectorial por defecto
      showSelect(sectorialSelect);
      hideSelect(subsectorialSelect);
      hideSelect(actividadSelect);
      sectorialSelect.required = true;
      subsectorialSelect.required = false;
      actividadSelect.required = false;
    }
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
    if (!actividadSelect || !actividadCodigoInput) return;

    resetSelect(actividadSelect, "Selecciona una actividad económica", { disabled: false });
    actividadCodigoInput.value = "";

    const sec = (macroObj?.sectoriales || []).find((s) => s.value === sectorialValue);
    if (!sec || !Array.isArray(sec.actividades)) return;

    sec.actividades.forEach((act) => {
      const opt = document.createElement("option");
      opt.value = act.name;
      opt.textContent = `${act.name} [${act.code}]`;
      opt.dataset.code = act.code;
      actividadSelect.appendChild(opt);
    });
  }

  function onMacrosectorChange() {
    if (!macrosectorSelect || !sectorialSelect || !actividadSelect || !actividadCodigoInput) return;

    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    resetSelect(actividadSelect, "Selecciona una actividad económica");
    actividadCodigoInput.value = "";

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

    // Si solo tiene actividades, llenar directamente
    if (!Array.isArray(macroObj.sectoriales) && Array.isArray(macroObj.actividades)) {
      resetSelect(actividadSelect, "Selecciona una actividad económica", { disabled: false });
      macroObj.actividades.forEach((act) => {
        const opt = document.createElement("option");
        opt.value = act.name;
        opt.textContent = `${act.name} [${act.code}]`;
        opt.dataset.code = act.code;
        actividadSelect.appendChild(opt);
      });
      enableSelect(actividadSelect);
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
    if (!sectorialSelect || !actividadSelect || !actividadCodigoInput) return;

    const subObj = (macroObj.subsectoriales || []).find(s => s.value === subValue);

    // Reset
    resetSelect(sectorialSelect, "Selecciona un sectorial", { disabled: false });
    resetSelect(actividadSelect, "Selecciona una actividad económica");
    actividadCodigoInput.value = "";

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

  // Modificada: solo llena actividades
  function onSectorialChange() {
    const macroObj = MACROSECTOR_DATA.find(m => m.value === macrosectorSelect?.value);
    if (!macroObj || !sectorialSelect || !actividadSelect || !actividadCodigoInput) return;

    resetSelect(actividadSelect, "Selecciona una actividad económica", { disabled: false });
    actividadCodigoInput.value = "";
    showSelect(actividadSelect);

    // Caso nivel extra (COMERCIO / TRANSPORTE): actividades dependen de subsectorial + sectorial
    if (macrosectoresConNivelExtra.includes(macroObj.value)) {
      const subValue = subsectorialSelect?.value;
      const subObj = (macroObj.subsectoriales || []).find(s => s.value === subValue);
      const secObj = (subObj?.sectoriales || []).find(s => s.value === sectorialSelect.value);

      if (!secObj || !Array.isArray(secObj.actividades)) return;

      secObj.actividades.forEach(act => {
        const opt = document.createElement("option");
        opt.value = act.name;
        opt.textContent = `${act.name} [${act.code}]`;
        opt.dataset.code = act.code;
        actividadSelect.appendChild(opt);
      });

      enableSelect(actividadSelect);
      return;
    }

    // Caso normal (3 niveles): actividades dependen de macroObj.sectoriales
    fillActividadesFromSectorial(macroObj, sectorialSelect.value);
    enableSelect(actividadSelect);
  }

  function onActividadChange() {
    if (!actividadSelect || !actividadCodigoInput) return;
    const selected = actividadSelect.selectedOptions[0];
    actividadCodigoInput.value = selected?.dataset.code || "";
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
    if (economicoData && Array.isArray(economicoData.macrosectors)) {
      MACROSECTOR_DATA = economicoData.macrosectors;
      populateMacrosectors();
    } else {
      // fallback: si no viene el JSON, no revienta todo
      console.error("[ECONOMICO] JSON inválido o sin 'macrosectors'");
    }

    // Listeners económicos (solo si existen los elementos)
    if (macrosectorSelect) {
      macrosectorSelect.addEventListener("change", () => {
        onMacrosectorChange();
        // al cambiar macro, limpiar actividades
        if (actividadSelect) resetSelect(actividadSelect, "Selecciona una actividad económica");
        if (actividadCodigoInput) actividadCodigoInput.value = "";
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
        resetSelect(actividadSelect, "Selecciona una actividad económica");
        hideSelect(actividadSelect);
        if (actividadCodigoInput) actividadCodigoInput.value = "";
      });
    }

    if (actividadSelect) {
      actividadSelect.addEventListener("change", onActividadChange);
    }

    // Estado inicial económicos
    if (sectorialSelect) resetSelect(sectorialSelect, "Selecciona un sectorial");
    if (actividadSelect) resetSelect(actividadSelect, "Selecciona una actividad económica");
    if (subsectorialSelect) hideSelect(subsectorialSelect);
  })();
});
