// Carga dinámica de regiones, provincias y comunas
// Compatible 1:1 con estructura_territorial.json (usa codigo + nombre)

fetch(window.ESTRUCTURA_TERRITORIAL_JSON)
  .then(response => response.json())
  .then(data => {
    const regiones = data.regiones;

    const regionSelect = document.getElementById('region-select');
    const provinciaSelect = document.getElementById('provincia-select');
    const comunaSelect = document.getElementById('comuna-select');

    // Limpieza inicial
    regionSelect.innerHTML = '<option value="">Seleccione una región</option>';
    provinciaSelect.innerHTML = '<option value="">Seleccione una provincia</option>';
    comunaSelect.innerHTML = '<option value="">Seleccione una comuna</option>';

    // Poblar regiones
    regiones.forEach(region => {
      const opt = document.createElement('option');
      opt.value = region.codigo;        // CLAVE: usar codigo
      opt.textContent = region.nombre;  // TEXTO visible
      regionSelect.appendChild(opt);
    });

    // Cambio de región → provincias
    regionSelect.addEventListener('change', function () {
      provinciaSelect.innerHTML = '<option value="">Seleccione una provincia</option>';
      comunaSelect.innerHTML = '<option value="">Seleccione una comuna</option>';

      const region = regiones.find(r => r.codigo === this.value);
      if (!region) return;

      region.provincias.forEach(provincia => {
        const opt = document.createElement('option');
        opt.value = provincia.codigo;
        opt.textContent = provincia.nombre;
        provinciaSelect.appendChild(opt);
      });
    });

    // Cambio de provincia → comunas
    provinciaSelect.addEventListener('change', function () {
      comunaSelect.innerHTML = '<option value="">Seleccione una comuna</option>';

      const region = regiones.find(r => r.codigo === regionSelect.value);
      if (!region) return;

      const provincia = region.provincias.find(p => p.codigo === this.value);
      if (!provincia) return;

      provincia.comunas.forEach(comuna => {
        const opt = document.createElement('option');
        opt.value = comuna.codigo;
        opt.textContent = comuna.nombre;
        comunaSelect.appendChild(opt);
      });
    });
  })
  .catch(error => {
    console.error('Error cargando estructura territorial:', error);
  });
// ====== Carga de datos ======
const usuario = JSON.parse(localStorage.getItem("usuarioActivo"));
if (!usuario) {
  alert("Debes iniciar sesión.");
  window.location.href = "/";
}

// clave por usuario
const key = "resultados_" + usuario.usuario;
const historicos = JSON.parse(localStorage.getItem(key)) || [];

// normalizador / id de establecimiento
const slug = (s) => (s || "sin-establecimiento")
  .normalize("NFD").replace(/[\u0300-\u036f]/g,"")
  .toLowerCase().trim().replace(/[^a-z0-9]+/g,"-");

// lista de establecimientos (id, nombre)
const estMap = new Map();
historicos.forEach(r => {
  const id = r.establecimientoId || slug(r.establecimiento);
  if (!estMap.has(id)) estMap.set(id, { id, nombre: r.establecimiento || "Sin nombre" });
});
const establecimientos = [...estMap.values()];

// UI: poblar select
const selEst = document.getElementById("selEst");
establecimientos.forEach(e => {
  const opt = document.createElement("option");
  opt.value = e.id; opt.textContent = e.nombre;
  selEst.appendChild(opt);
});
if (!establecimientos.length) selEst.innerHTML = '<option value="">(sin datos)</option>';

// refs UI
const selOrden = document.getElementById("selOrden");
const ultPct = document.getElementById("ultPct");
const ultFecha = document.getElementById("ultFecha");
const ultEst   = document.getElementById("ultEst");
const tbodyHist = document.getElementById("tbodyHist");

document.getElementById("volver").onclick = () => history.back();
document.getElementById("btnHistoricos").onclick = () => {
  document.getElementById("tablaWrap").classList.toggle("d-none");
};

// ====== Helpers ======
const fmtFecha = (iso) => {
  const d = new Date(iso);
  return isNaN(d) ? "–" :
    `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
};

function datosPorEst(id) {
  const rows = historicos
    .filter(r => (r.establecimientoId || slug(r.establecimiento)) === id)
    .map(r => ({ ...r, fecha: new Date(r.timestamp) }))
    .sort((a,b) => a.fecha - b.fecha);

  // labels (categoría) → evita depender del adapter de fechas
  const labels = rows.map(r => fmtFecha(r.timestamp));
  const global = rows.map(r => r.resultadoGeneral ?? null);

  // 10 series (una por ámbito)
  const ambitos = Array.from({length: 10}, (_,i) =>
    rows.map(r => Array.isArray(r.resultadosPorBloque) ? r.resultadosPorBloque[i] ?? null : null)
  );

  return { rows, labels, global, ambitos };
}

// ====== Charts ======
let chartGlobal, chartAmbitos;

function renderTodo() {
  const id = selEst.value || (establecimientos[0]?.id ?? "");
  if (!id) return;

  const { rows, labels, global, ambitos } = datosPorEst(id);

  // Metadata del último registro
  const last = rows[rows.length - 1];
  if (last) {
    ultPct.textContent = (last.resultadoGeneral ?? 0).toFixed(1);
    ultFecha.textContent = fmtFecha(last.timestamp);
    ultEst.textContent = last.establecimiento || "–";
  }

  // Tabla histórica
  tbodyHist.innerHTML = rows.map(r => `
    <tr>
      <td>${fmtFecha(r.timestamp)}</td>
      <td>${r.añoReporte ?? ""}</td>
      <td>${(r.resultadoGeneral ?? 0).toFixed(1)}%</td>
      <td>${r.comentarios ? r.comentarios.replace(/</g,"&lt;") : "—"}</td>
    </tr>
  `).join("");

  // Orden labels (si eliges "Año" no cambiamos datos; es solo una etiqueta de agrupación)
  if (selOrden.value === "anio") {
    // etiquetas solo por año (si hay varias en el año, quedan repetidas; está bien para una vista rápida)
    for (let i=0; i<labels.length; i++) labels[i] = String(rows[i].añoReporte ?? new Date(rows[i].timestamp).getFullYear());
  }

  // Chart Global
  const dataGlobal = {
    labels,
    datasets: [{
      label: "Resultado global",
      data: global,
      tension: 0.3,
      pointRadius: 3,
      spanGaps: true
    }]
  };
  if (chartGlobal) chartGlobal.destroy();
  chartGlobal = new Chart(document.getElementById("chartGlobal").getContext("2d"), {
    type: "line",
    data: dataGlobal,
    options: {
      responsive: true,
      scales: {
        y: { suggestedMin: 0, suggestedMax: 100, ticks: { callback: v => v + "%" } }
      },
      plugins: { legend: { display: true } }
    }
  });

  // Chart 10 ámbitos (10 líneas)
  const colores = Chart.defaults.color; // dejar paleta por defecto
  const dsAmbitos = ambitos.map((serie, i) => ({
    label: `Ámbito ${i+1}`,
    data: serie,
    tension: 0.3,
    pointRadius: 2,
    spanGaps: true
  }));
  if (chartAmbitos) chartAmbitos.destroy();
  chartAmbitos = new Chart(document.getElementById("chartAmbitos").getContext("2d"), {
    type: "line",
    data: { labels, datasets: dsAmbitos },
    options: {
      responsive: true,
      scales: {
        y: { suggestedMin: 0, suggestedMax: 100, ticks: { callback: v => v + "%" } }
      },
      plugins: {
        legend: { position: "bottom" }
      }
    }
  });
}

// eventos
selEst.addEventListener("change", renderTodo);
selOrden.addEventListener("change", renderTodo);

// render inicial
if (establecimientos.length) {
  selEst.value = establecimientos[0].id;
  renderTodo();
} else {
  document.getElementById("boxUltimo").classList.replace("alert-success","alert-warning");
  document.getElementById("boxUltimo").firstElementChild.innerHTML =
    "<strong>No hay históricos aún.</strong> Realiza tu primer diagnóstico para ver series de tiempo.";
}
