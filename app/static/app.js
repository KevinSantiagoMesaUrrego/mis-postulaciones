const API = "/api/postulaciones";
const ESTADOS = {
  postulado: "Postulado",
  entrevista: "Entrevista",
  prueba_tecnica: "Prueba técnica",
  oferta: "Oferta",
  rechazado: "Rechazado",
};
const $ = (id) => document.getElementById(id);
const formulario = $("formulario");

async function pedir(url, metodo = "GET", datos) {
  const respuesta = await fetch(url, {
    method: metodo,
    headers: datos ? { "Content-Type": "application/json" } : {},
    body: datos ? JSON.stringify(datos) : undefined,
  });
  if (!respuesta.ok) throw new Error(`La API respondió ${respuesta.status}`);
  return respuesta.status === 204 ? null : respuesta.json();
}

// textContent evita que un texto guardado se ejecute como HTML.
function celda(contenido) {
  const td = document.createElement("td");
  if (typeof contenido === "string") td.textContent = contenido;
  else td.append(contenido);
  return td;
}

function crearFila(p) {
  const selector = document.createElement("select");
  selector.setAttribute("aria-label", `Estado de ${p.empresa}`);
  for (const [valor, nombre] of Object.entries(ESTADOS)) {
    selector.add(new Option(nombre, valor, false, valor === p.estado));
  }
  selector.addEventListener("change", () =>
    ejecutar(() => pedir(`${API}/${p.id}/estado`, "PATCH", { estado: selector.value }))
  );

  const boton = document.createElement("button");
  boton.textContent = "Eliminar";
  boton.setAttribute("aria-label", `Eliminar ${p.empresa}`);
  boton.addEventListener("click", () => {
    if (confirm(`¿Eliminar la postulación a ${p.empresa}?`)) {
      ejecutar(() => pedir(`${API}/${p.id}`, "DELETE"));
    }
  });

  const fila = document.createElement("tr");
  fila.append(...[p.fecha, p.empresa, p.cargo, p.portal,p.notas, selector, boton].map(celda));
  return fila;
}

async function actualizar() {
  const [lista, resumen] = await Promise.all([pedir(API), pedir("/api/estadisticas")]);
  $("filas").replaceChildren(...lista.map(crearFila));
  $("vacio").hidden = lista.length > 0;
  $("total").textContent = resumen.total;
  $("entrevistas").textContent = resumen.por_estado.entrevista;
  $("ofertas").textContent = resumen.por_estado.oferta;
  $("tasa").textContent = `${resumen.tasa_respuesta} %`;
}

// Hace una acción, recarga los datos y muestra el error si algo falla.
async function ejecutar(accion) {
  $("mensaje").textContent = "";
  try {
    await accion();
    await actualizar();
    return true;
  } catch (error) {
    $("mensaje").textContent = `No se pudo completar. ${error.message}`;
    return false;
  }
}

function ponerFechaDeHoy() {
  const hoy = new Date();
  hoy.setMinutes(hoy.getMinutes() - hoy.getTimezoneOffset());
  formulario.fecha.value = hoy.toISOString().slice(0, 10);
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const datos = Object.fromEntries(new FormData(formulario));
  if (await ejecutar(() => pedir(API, "POST", datos))) {
    formulario.reset();
    ponerFechaDeHoy();
  }
});

ponerFechaDeHoy();
ejecutar(async () => {});
