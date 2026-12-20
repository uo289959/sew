"use strict";
class Formulario{

puntuacion;
dureza;
descripcion;
usuario;

constructor(){
    this.puntuacion=0;
    const boton = document.querySelector("form button[type='submit']");
    boton.addEventListener("click", this.analizar.bind(this));
}

analizar(event) { 
    event.preventDefault(); 
    this.puntuacion = 0; 

    const form = event.target.closest("form");

        const numeroEtapa = form.querySelector('input[name="numeroEtapa"]').value;
        const fechaEtapa = form.querySelector('input[name="fechaEtapa"]').value;
        const salida = form.querySelector('select[name="salida"]').value;
        const llegada = form.querySelector('select[name="llegada"]').value;
        const tipo = form.querySelector('input[name="tipo"]:checked');
        const hitos = Array.from(form.querySelectorAll('input[name="hitos"]:checked'))
                   .map(h => h.value);
        const longitud = form.querySelector('input[name="longitud"]').value;
        const desnivel = form.querySelector('input[name="desnivel"]').value;

        if (Number(numeroEtapa) === 13) this.puntuacion++;
        if (fechaEtapa === "2026-09-04") this.puntuacion++;
        if (salida === "Almuñécar") this.puntuacion++;
        if (llegada === "Loja") this.puntuacion++;
        if (tipo !== null && tipo.value === "mediaMontana") this.puntuacion++;
        if (hitos.length === 2 && hitos.includes("puerto")
            && hitos.includes("sprintIntermedio")) this.puntuacion++;
        if (longitud !== "" && Number(longitud) === 192.8) this.puntuacion++;
        if (desnivel !== "" && Number(desnivel) === 3400) this.puntuacion++;

        this.dureza = form.querySelector('input[name="dureza"]').value;
        this.descripcion = form.querySelector('textarea[name="descripcion"]').value;
        this.usuario = form.querySelector('input[name="nombre"]').value;

        this.calificar();
    }

    calificar() {
        const anterior = document.querySelector("main p[data-resultado]");
        if (anterior !== null) anterior.remove();

    const parrafo = document.createElement("p");
        parrafo.setAttribute("data-resultado", "");
        parrafo.textContent = this.usuario + " has obtenido " + this.puntuacion +
        " puntos, la dureza que has asignado a la etapa es " + this.dureza +
        " y tu descripción " + this.descripcion;

       document.querySelector("form").insertAdjacentElement("afterend", parrafo);
    }

}

const formulario = new Formulario();