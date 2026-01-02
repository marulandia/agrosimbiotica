// JS para selects de región/provincia/comuna y gestión de tarjeta empresa
document.addEventListener("DOMContentLoaded", function () {
  // Pares de selects (usuario y empresa)
  const selects = [
    { region: "id_region", provincia: "id_provincia", comuna: "id_comuna" },
    { region: "id_region_empresa", provincia: "id_provincia_empresa", comuna: "id_comuna_empresa" },
  ];

  function resetSelect(selectEl, placeholder) {
    if (!selectEl) return;
    selectEl.innerHTML = `<option value="">${placeholder}</option>`;
  }

  function setupTerritorialSelects(regionId, provinciaId, comunaId) {
    const regionSelect = document.getElementById(regionId);
    const provinciaSelect = document.getElementById(provinciaId);
    const comunaSelect = document.getElementById(comunaId);
    if (!regionSelect || !provinciaSelect || !comunaSelect) return;

    // Defaults
    resetSelect(regionSelect, "Seleccione una región");
    resetSelect(provinciaSelect, "Seleccione una provincia");
    resetSelect(comunaSelect, "Seleccione una comuna");

    fetch(window.ESTRUCTURA_TERRITORIAL_JSON, { cache: "no-store" })
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status} al cargar JSON territorial`);
        return r.json();
      })
      .then((data) => {
        const regiones = data.regiones || [];

        // Regiones
        regiones.forEach((r) => {
          const opt = document.createElement("option");
          opt.value = r.codigo;     // en tu JSON el campo es "codigo" :contentReference[oaicite:5]{index=5}
          opt.textContent = r.nombre;
          regionSelect.appendChild(opt);
        });

        // Región → provincias
        regionSelect.addEventListener("change", () => {
          resetSelect(provinciaSelect, "Seleccione una provincia");
          resetSelect(comunaSelect, "Seleccione una comuna");

          const region = regiones.find((rr) => rr.codigo === regionSelect.value);
          if (!region) return;

          (region.provincias || []).forEach((p) => {
            const opt = document.createElement("option");
            opt.value = p.codigo;
            opt.textContent = p.nombre;
            provinciaSelect.appendChild(opt);
          });
        });

        // Provincia → comunas
        provinciaSelect.addEventListener("change", () => {
          resetSelect(comunaSelect, "Seleccione una comuna");

          const region = regiones.find((rr) => rr.codigo === regionSelect.value);
          if (!region) return;

          const provincia = (region.provincias || []).find((pp) => pp.codigo === provinciaSelect.value);
          if (!provincia) return;

          (provincia.comunas || []).forEach((c) => {
            const opt = document.createElement("option");
            opt.value = c.codigo;
            opt.textContent = c.nombre;
            comunaSelect.appendChild(opt);
          });
        });
      })
      .catch((err) => {
        console.error("Error cargando estructura territorial:", err);
      });
  }

  // Inicializar selects para usuario y empresa
  selects.forEach((sel) => setupTerritorialSelects(sel.region, sel.provincia, sel.comuna));

  // --- Mostrar/ocultar tarjeta empresa y manejar required/disabled ---
  const tipoUsuario = document.getElementById("tipo_usuario");
  const empresaCard = document.getElementById("empresaCard");

  // Todos los inputs/selects dentro de la tarjeta empresa
  const empresaFields = empresaCard ? Array.from(empresaCard.querySelectorAll("input, select, textarea")) : [];

  function setEmpresaEnabled(enabled) {
    if (!empresaCard) return;

    // Mostrar/ocultar
    empresaCard.style.display = enabled ? "" : "none";

    // Habilitar/deshabilitar + required solo cuando corresponde
    empresaFields.forEach((el) => {
      el.disabled = !enabled;

      // Ajusta required solo en los que realmente quieres exigir (en tu HTML algunos ya vienen required)
      if (el.id === "id_region_empresa" || el.id === "id_provincia_empresa" || el.id === "id_comuna_empresa" || el.id === "id_calle_numero_empresa") {
        el.required = enabled;
      }

      // Si se desactiva, limpiar valores para evitar que se manden datos basura
      if (!enabled) el.value = "";
    });

    // Si se desactiva, también resetea selects dependientes
    if (!enabled) {
      const r = document.getElementById("id_region_empresa");
      const p = document.getElementById("id_provincia_empresa");
      const c = document.getElementById("id_comuna_empresa");
      resetSelect(r, "Seleccione una región");
      resetSelect(p, "Seleccione una provincia");
      resetSelect(c, "Seleccione una comuna");
    }
  }

  if (tipoUsuario && empresaCard) {
    tipoUsuario.addEventListener("change", function () {
      setEmpresaEnabled(this.value === "juridica");
    });

    // Estado inicial
    setEmpresaEnabled(tipoUsuario.value === "juridica");
  }
});
