class Carrusel {
    busqueda;
    actual;
    maximo;
    datos;
    fotografias;

    constructor(stringBusqueda) {
        this.busqueda = stringBusqueda;
        this.actual = 0;
        this.maximo = 5;
        this.datos = null;
        this.fotografias = [];
    }

    getFotografias() {
        const flickrAPI =
            "https://api.flickr.com/services/feeds/photos_public.gne?jsoncallback=?";

        $.getJSON(flickrAPI, {
            tags: this.busqueda,
            tagmode: "any",
            format: "json"
        })
        .done((data) => {
            this.datos = data;
            this.procesarJSONFotografias();
        })
        .fail(() => {
            console.error("No se pudieron obtener las fotografías de Flickr");
        });
    }

    procesarJSONFotografias() {
        this.fotografias = [];

        $.each(this.datos.items, (i, item) => {
            const imagen = item.media.m.replace("_m.jpg", "_z.jpg");

            this.fotografias.push({
                titulo: item.title,
                imagen: imagen,
                enlace: item.link
            });

            if (this.fotografias.length === this.maximo) {
                return false;
            }
        });

        if (this.fotografias.length > 0) {
            this.mostrarFotografias();
        }
    }

    mostrarFotografias() {
        const articulo = $("<article></article>");

        const titulo = $("<h2></h2>")
            .text("Instantáneas de LaVuelta");

        const imagen = $("<img />")
            .attr("id", "imagenCarrusel")
            .attr("src", this.fotografias[this.actual].imagen)
            .attr("alt", this.fotografias[this.actual].titulo || "Fotografía de La Vuelta Ciclista a España 2026");

        articulo.append(titulo);
        articulo.append(imagen);

                $("main > h2").first().after(articulo);

        setInterval(this.cambiarFotografia.bind(this), 3000);
    }

    cambiarFotografia() {
        this.actual++;

        if (this.actual >= this.fotografias.length) {
            this.actual = 0;
        }

        $("#imagenCarrusel")
            .attr("src", this.fotografias[this.actual].imagen)
            .attr("alt", this.fotografias[this.actual].titulo || "Fotografía de La Vuelta Ciclista a España 2026");
    }
}

const carrusel = new Carrusel("Vuelta a España");
carrusel.getFotografias();

