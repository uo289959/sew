"use strict";
class Noticias{

    busqueda;
    url;

    constructor(){
        this.busqueda = '"Burgos BH" | "Vuelta a España 2026"';
        this.url = "https://api.thenewsapi.com/v1/news/all";
    }

    buscar(){

        const apiToken = "jijd5T3DDiYdgqp10C0ZceVLyw2qsEyJzuW2bde1";

        const parametros = new URLSearchParams({
            api_token: apiToken,
            search: this.busqueda,
            language: "es",
            limit: 3
        });

        return fetch(this.url + "?" + parametros)
            .then(respuesta => {
                if (!respuesta.ok) {
                    throw new Error("Error " + respuesta.status);
                }
                return respuesta.json();
            });
    }

    
    procesarInformacion(datos){

        const lista = [];

        for (const noticia of datos.data) {
            lista.push({
                titulo: noticia.title,
                descripcion: noticia.description,
                url: noticia.url,
                imagen: noticia.image_url,
                fecha: noticia.published_at,
                fuente: noticia.source
            });
        }

        return lista;
    }

    
        mostrarNoticias(lista){

        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Noticias"));

        if (lista.length === 0) {
            seccion.append($("<p></p>").text("No se han encontrado noticias."));
        }

        for (const noticia of lista) {
            seccion.append($("<h4></h4>").text(noticia.titulo));
            seccion.append($("<p></p>").text(noticia.descripcion));
            seccion.append($("<p></p>").append(
                $("<a></a>").attr("href", noticia.url).text("Leer en " + noticia.fuente)));
        }

        $("main").append(seccion);
    }

}

const noticias = new Noticias();
noticias.buscar()
    .then(datos => noticias.mostrarNoticias(noticias.procesarInformacion(datos)))
    .catch(error => console.error("No se pudieron obtener las noticias: " + error.message));