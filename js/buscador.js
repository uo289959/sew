"use strict";
class Buscador {

    constructor() {
        const lupa = document.querySelector("search > label > img");
        const campo = document.querySelector("search > input");

        lupa.addEventListener("click", this.buscar.bind(this));

        campo.addEventListener("keypress", (evento) => {
            if (evento.key === "Enter") {
                this.buscar();
            }
        });
    }

    limpiar_busqueda() {
        document.querySelectorAll("mark").forEach(function (marca) {
            marca.replaceWith(document.createTextNode(marca.textContent));
        });

        document.querySelector("body").normalize();
    }

    buscar() {
        this.limpiar_busqueda();

        const resultados = [];
        const texto = document.querySelector("search > input").value;

        if (texto !== "") {
            const escapado = texto.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
            const regexp = new RegExp(escapado, "gi");

            const recorrido = document.createTreeWalker(
                document.querySelector("body"), NodeFilter.SHOW_TEXT);

            let nodo = recorrido.nextNode();

            while (nodo) {
                regexp.lastIndex = 0;
                if (regexp.test(nodo.textContent)) {
                    resultados.push(nodo);
                }
                nodo = recorrido.nextNode();
            }

            resultados.forEach(function (nodo) {
                const partes = nodo.textContent.split(new RegExp(`(${escapado})`, 'gi'));

    nodo.replaceWith(...partes.map((parte, indice) => {
        if (indice % 2 === 0) return document.createTextNode(parte);

        const marca = document.createElement('mark');
        marca.textContent = parte;
        return marca;
    }));
            });
        }
    }
}

const buscador = new Buscador();