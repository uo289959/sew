"use strict";
class Ciclista {
    constructor(dorsal, nombre, apellidos, fechaNacimiento, nacionalidad, nacionalidadCodigo) {
        this.dorsal = dorsal;
        this.nombre = nombre;
        this.apellidos = apellidos;
        this.fechaNacimiento = fechaNacimiento;
        this.nacionalidad = nacionalidad;
        this.nacionalidadCodigo = nacionalidadCodigo;
    }

    getNombreCompleto() {
        return this.nombre + " – " + this.apellidos;
    }

    getDorsal() {
        return this.dorsal;
    }

    getInformacionAdicional() {
        return this.fechaNacimiento + ", " + this.nacionalidad;
    }
}


class Equipo{
    nombreEquipo;
    codigo;
    pais;
    nombreDirector;
    categoria;
    paginaWeb;
    alineacion = [];
    
    constructor(equipo, codigo, pais){
        this.nombreEquipo=equipo;
        this.codigo=codigo;
        this.pais=pais;
    }

    rellenarAtributos(director,categoria, web){
        this.nombreDirector=director;
        this.categoria=categoria;
        this.paginaWeb=web;
    }

    datosBasicos(){
        return this.nombreEquipo + " " + this.codigo;
    }

    getPais(){
        return this.pais;
    }

    getInformacionSecundaria(){
       return "<ul>" + 
                "<li>" + this.nombreDirector + "</li>" +
                "<li>" + this.categoria + "</li>" +
                "</ul>"
    }

    getPaginaWeb(){
        const parrafo = document.createElement("p");
        const enlace = document.createElement("a");
        enlace.href = this.paginaWeb;
        enlace.textContent = this.nombreEquipo;
        parrafo.appendChild(document.createTextNode("Ficha oficial del equipo: "));
        parrafo.appendChild(enlace);
        document.querySelector("section").appendChild(parrafo);
    }

    async leerEquipo(){
        try {
            const respuesta = await fetch("js/lavuelta.json");
            if (!respuesta.ok) throw new Error("No se encontró el archivo JSON");
            const datos = await respuesta.json();
            const miEquipo = datos.equipos.find(e => e.codigo_uci === this.codigo);
            this.alinearCiclistas(miEquipo.corredores);
            this.mostrarAlineacion();
        } catch (error) {
            console.error("No se pudo leer la alineación: " + error.message);
        }
    }

    alinearCiclistas(corredores){
        corredores.forEach(corredor => { 
            this.alineacion.push(new Ciclista(
            corredor.dorsal,
            corredor.nombre,
            corredor.apellidos,
            corredor.fecha_nacimiento,
            corredor.nacionalidad,
            corredor.nacionalidad_codigo
        ));
            
        });
    }

    mostrarAlineacion() {
    const seccion = document.querySelector("main > section:last-of-type");

    this.alineacion
        .sort((a, b) => a.getDorsal() - b.getDorsal())
        .forEach(ciclista => {

            const articulo = document.createElement("article");

            const h2 = document.createElement("h2");
            h2.textContent = ciclista.getNombreCompleto();

            const img = document.createElement("img");
            img.src = "multimedia/ciclismo.png";
            img.alt = "Icono de ciclista genérico";
            img.width = 128;
            img.height = 128;

            const dorsal = document.createElement("p");
            dorsal.textContent = ciclista.getDorsal();

            const info = document.createElement("p");
            info.textContent = ciclista.getInformacionAdicional();

            articulo.append(h2, img, dorsal, info);

            seccion.appendChild(articulo);
        });
    }

}

const equipo = new Equipo("Burgos-Burpellet-BH", "BBH", "España");
    equipo.rellenarAtributos("Damien Garcia y Jesus Ezquerra", "UCI ProTeam", "https://www.lavuelta.es/es/equipo/BBH/burgos-burpellet-bh");

    const section = document.createElement("section");
    const h3 = document.createElement("h3");

    h3.textContent = equipo.datosBasicos() + " - " + equipo.getPais();
    section.appendChild(h3);

    section.insertAdjacentHTML("beforeend", equipo.getInformacionSecundaria());

    const encabezadoEquipo = document.querySelector("h2");

    encabezadoEquipo.insertAdjacentElement("afterend", section);

    equipo.getPaginaWeb();
    equipo.leerEquipo();