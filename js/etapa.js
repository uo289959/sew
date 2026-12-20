"use strict";
class Etapa {

    constructor() {
        this.archivo = document.querySelector('input[type="file"]');
        this.xml = null;

        this.archivo.addEventListener("change", () => {
            this.cargarArchivo();
        });
    }

    cargarArchivo() {
        const archivo = this.archivo.files[0];

        if (archivo) {
            const lector = new FileReader();

            lector.onload = () => {
                this.xml = lector.result;
                this.procesarXML();
            };

            lector.readAsText(archivo);
        }
    }

    procesarXML() {

        const documentoXML = $.parseXML(this.xml);
        this.documentoXML = documentoXML;

        const xml = $(documentoXML);

        const buscar = (nombre) =>
            xml.find("*").filter(function () {
                return this.localName === nombre;
            });

        this.num_etapa = buscar("numeroEtapa").text();
        this.salida_etapa = buscar("lugarInicio").text();
        this.meta_etapa = buscar("lugarFinal").text();
        this.fecha_etapa = buscar("fechaEtapa").text();

        this.longitud = buscar("longitudEtapa").text();
        this.desnivel = buscar("desnivel").text();

        this.tiempo_ganador = this.formatearTiempo(buscar("tiempoEtapa").text());

        this.coord_salida_longitud = buscar("coordenadasSalida")
            .find("*")
            .filter(function () {
                return this.localName === "longitud";
            })
            .attr("valor");

        this.coord_salida_latitud = buscar("coordenadasSalida")
            .find("*")
            .filter(function () {
                return this.localName === "latitud";
            })
            .attr("valor");

        this.coord_meta_longitud = buscar("coordenadasLlegada")
            .find("*")
            .filter(function () {
                return this.localName === "longitud";
            })
            .attr("valor");

        this.coord_meta_latitud = buscar("coordenadasLlegada")
            .find("*")
            .filter(function () {
                return this.localName === "latitud";
            })
            .attr("valor");

        this.actualizarTitulo();
        this.generarInformacionGeneral();
        this.generarClasificaciones();
        this.generarMultimedia();
        this.generarAltimetria();
        const cargador = new CargadorKML();
        cargador.leerArchivoKML();
        this.limpiarSelector();
    }

    actualizarTitulo() {

        $("h2").text(
            "Etapa " + this.num_etapa + ": " +
            this.salida_etapa + " a " +
            this.meta_etapa + " (" +
            this.fecha_etapa + ")"
        );
    }

    generarInformacionGeneral() {

        const seccion = document.createElement("section");

        const titulo = document.createElement("h3");
        titulo.textContent = "Datos";

        seccion.appendChild(titulo);

        const lista = document.createElement("ul");

        const datos = [
            "Longitud: " + this.longitud + " Km",
            "Desnivel: " + this.desnivel + " metros",
            "Coordenadas de salida: " +
                this.coord_salida_latitud + ", " +
                this.coord_salida_longitud,
            "Coordenadas de meta: " +
                this.coord_meta_latitud + ", " +
                this.coord_meta_longitud,
            "Tiempo del ganador: " + this.tiempo_ganador
        ];

        datos.forEach(dato => {

            const elemento = document.createElement("li");
            elemento.textContent = dato;

            lista.appendChild(elemento);
        });

        seccion.appendChild(lista);

        const tituloReferencias = document.createElement("h4");
        tituloReferencias.textContent = "Referencias";

        seccion.appendChild(tituloReferencias);

        const listaReferencias = document.createElement("ul");

        const referencias = $(this.documentoXML)
            .find("*")
            .filter(function () {
                return this.localName === "referencia";
            });

        const nombresReferencias = [
            "Marca - Información de la etapa",
            "Wikipedia - Almuñécar",
            "La Vuelta - Página oficial"
        ];

        referencias.each(function (indice) {

            const elemento = document.createElement("li");
            const enlace = document.createElement("a");

            const url = $(this).text();

            enlace.href = url;
            enlace.textContent = nombresReferencias[indice] || url;
            enlace.target = "_blank";

            elemento.appendChild(enlace);
            listaReferencias.appendChild(elemento);
        });

        seccion.appendChild(listaReferencias);

        $("h2").after(seccion);
    }

        formatearTiempo(duracion) {

        const horas = /(\d+)H/.exec(duracion);
        const minutos = /(\d+)M/.exec(duracion);
        const segundos = /(\d+)S/.exec(duracion);

        let texto = "";

        if (horas) {
            texto += Number(horas[1]) + " h ";
        }
        if (minutos) {
            texto += Number(minutos[1]) + " min ";
        }
        if (segundos && Number(segundos[1]) > 0) {
            texto += Number(segundos[1]) + " s";
        }

        return texto.trim() || "0 s";
    }

    generarClasificaciones() {

        const seccion = document.createElement("section");

        const titulo = document.createElement("h3");
        titulo.textContent = "Clasificaciones";

        seccion.appendChild(titulo);

        const clasificaciones = [
            {
                nombre: "Clasificación de la etapa",
                elemento: "clasificacionEtapa"
            },
            {
                nombre: "Clasificación general",
                elemento: "clasificacionGeneral"
            },
            {
                nombre: "Clasificación general por equipos",
                elemento: "clasificacionEquipos"
            }
        ];

        clasificaciones.forEach(clasificacion => {

            const subtitulo = document.createElement("h4");
            subtitulo.textContent = clasificacion.nombre;

            seccion.appendChild(subtitulo);

            const lista = document.createElement("ol");

            const clasificados = $(this.documentoXML)
                .find("*")
                .filter(function () {
                    return this.localName === clasificacion.elemento;
                })
                .children();

            const formatear = (duracion) => this.formatearTiempo(duracion);

            clasificados.each(function () {

                const elemento = document.createElement("li");

                const nombre = $(this)
                    .find("*")
                    .filter(function () {
                        return this.localName === "nombre";
                    })
                    .text();

                elemento.textContent = nombre;

                const diferencia = $(this)
                    .find("*")
                    .filter(function () {
                        return this.localName === "diferencia";
                    })
                    .text();

                if (diferencia) {
                    elemento.textContent +=
                        " (Diferencia: +" + formatear(diferencia) + ")";
                }

                lista.appendChild(elemento);
            });

            seccion.appendChild(lista);
        });

        $("h2").next("section").after(seccion);
    }

        generarMultimedia() {

        const seccion = document.createElement("section");

        const titulo = document.createElement("h3");
        titulo.textContent = "Multimedia";

        seccion.appendChild(titulo);

        const buscar = (nombre) =>
            $(this.documentoXML)
                .find("*")
                .filter(function () {
                    return this.localName === nombre;
                });

        buscar("foto").each(function (indice) {
            const imagen = document.createElement("img");
            imagen.src = $(this).attr("archivo");
            imagen.alt = "Fotografía " + (indice + 1) + " de la etapa";
            seccion.appendChild(imagen);
        });

        const tipos = {mp4: "video/mp4", webm: "video/webm", mp3: "audio/mpeg", wav: "audio/wav", ogg: "audio/ogg"};

        const crear = (etiqueta, ruta) => {
            const medio = document.createElement(etiqueta);
            medio.controls = true;
            const fuente = document.createElement("source");
            fuente.src = ruta;
            fuente.type = tipos[ruta.split(".").pop().toLowerCase()];
            medio.appendChild(fuente);
            return medio;
        };

        buscar("video").each(function () {
            seccion.appendChild(crear("video", $(this).attr("archivo")));
        });

        buscar("podcast").each(function () {
            seccion.appendChild(crear("audio", $(this).attr("archivo")));
        });

        $("main > section").last().after(seccion);
    }

        generarAltimetria() {

        const seccion = document.createElement("section");

        const titulo = document.createElement("h3");
        titulo.textContent = "Altimetría";

        seccion.appendChild(titulo);

        const imagen = document.createElement("img");
        imagen.src = "xml/altimetria.svg";
        imagen.alt = "Gráfico de altimetría de la etapa " + this.num_etapa;

        seccion.appendChild(imagen);

        $("main > section").last().after(seccion);
    }

    limpiarSelector() {

        const parrafo = $("#archivoXML").parent();

        $("label[for='archivoXML']").remove();
        $("#archivoXML").remove();
        parrafo.remove();
    }
}


class CargadorKML {

    constructor() {
        this.ruta_kml = "xml/etapa.kml";
        this.xml = null;
        this.puntos_kml = [];
        this.salida = null;
    }

    leerArchivoKML() {

        fetch(this.ruta_kml)
            .then(respuesta => respuesta.text())
            .then(texto => {
                this.xml = texto;
                this.procesarArchivoKML();
                this.insertarCapaKML();
            })
            .catch(error => console.error("No se pudo leer el archivo KML:", error));
    }

        procesarArchivoKML() {

        const documentoXML = $.parseXML(this.xml);

        this.puntos_kml = [];

        $(documentoXML).find("Placemark").each((indice, placemark) => {

            const coordenadas = $(placemark).find("Point > coordinates").text().trim();

            if (coordenadas !== "") {

                const [longitud, latitud, altitud] = coordenadas.split(",");

                this.puntos_kml.push({
                    nombre: $(placemark).children("name").text(),
                    descripcion: $(placemark).children("description").text(),
                    longitud: parseFloat(longitud),
                    latitud: parseFloat(latitud),
                    altitud: parseFloat(altitud)
                });
            }
        });

        this.salida = this.puntos_kml[0];
    }

        insertarCapaKML() {

        const seccion = document.createElement("section");

        const titulo = document.createElement("h3");
        titulo.textContent = "Mapa dinámico";

        seccion.appendChild(titulo);

        const contenedor = document.createElement("div");

        seccion.appendChild(contenedor);

        $("main > section").last().after(seccion);

        const mapa = L.map(contenedor).setView(
            [this.salida.latitud, this.salida.longitud], 8);

        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        }).addTo(mapa);

        L.marker([this.salida.latitud, this.salida.longitud],
            { title: this.salida.nombre }).addTo(mapa);

        const kilometros = (punto) => {
            if (punto === this.salida) {
                return 0;
            }
            const km = /Km ([\d.]+)/.exec(punto.descripcion);
            return km ? parseFloat(km[1]) : Infinity;
        };

        const recorrido = [...this.puntos_kml]
            .sort((a, b) => kilometros(a) - kilometros(b))
            .map(punto => [punto.latitud, punto.longitud]);

        L.polyline(recorrido, { color: "red" }).addTo(mapa);
    }
}

const etapa = new Etapa();
