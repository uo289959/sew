class Ciudad{

    nombreCiudad;
    pais;
    gentilicio;
    poblacion;
    coordenadas;
    meteorologia;

    constructor(ciudad, pais, gentilicio){
        this.nombreCiudad=ciudad;
        this.pais=pais;
        this.gentilicio=gentilicio;
    }

    rellenarAtributos(poblacion, coordenadas){
        this.poblacion=poblacion;
        this.coordenadas=coordenadas;
    }

    getCiudad(){
        return this.nombreCiudad;
    }

    getPais(){
        return this.pais;
    }

    getInformacionSecundaria(){
        return "<ul>" + 
                "<li>" + this.gentilicio + "</li>" +
                "<li>" + this.poblacion + " habitantes </li>" +
                "</ul>"
    }

    escribeCoordenadas(){
        const mensaje = document.createElement("p");
        mensaje.textContent = "Las coordenadas de " +  this.nombreCiudad + 
        " son " +  this.coordenadas.latitud + ", "  + this.coordenadas.longitud;
        document.querySelector("section").appendChild(mensaje);
    }

    getMeteorologia(){

        const apiKey = "efc0062794320de76057763036d0a79f";

        const url = "https://api.openweathermap.org/data/2.5/weather";

        $.ajax({
            url: url,
            method: "GET",
            data: {
                lat: this.coordenadas.latitud,
                lon: this.coordenadas.longitud,
                mode: "xml",
                units: "metric",
                appid: apiKey
            },
            dataType: "xml"
        })

        .done((xml) => {

            this.meteorologia = xml;

            console.log("Información meteorológica:");
            console.log(this.meteorologia);

            const datos = this.procesarXML();
            this.mostrarMeteorologia(datos);

        })

        .fail(() => {
            console.error("No se pudieron obtener los datos meteorológicos");
        });
    }

    procesarXML(){

        const xml = this.meteorologia;

        const temperatura = $(xml).find("temperature").attr("value");
        const sensacionTermica = $(xml).find("feels_like").attr("value");
        const humedad = $(xml).find("humidity").attr("value");
        const presion = $(xml).find("pressure").attr("value");

        const velocidadViento = $(xml).find("wind speed").attr("value");
        const direccionViento = $(xml).find("wind direction").attr("name");

        const salidaSol = $(xml).find("city sun").attr("rise");
        const puestaSol = $(xml).find("city sun").attr("set");

        const icono = $(xml).find("weather").attr("icon");

        console.log("Temperatura: " + temperatura);
        console.log("Sensación térmica: " + sensacionTermica);
        console.log("Humedad: " + humedad);
        console.log("Presión: " + presion);
        console.log("Viento: " + velocidadViento + " " + direccionViento);
        console.log("Salida del sol: " + salidaSol);
        console.log("Puesta del sol: " + puestaSol);
        console.log("Icono: " + icono);

        return {
            temperatura: temperatura,
            sensacionTermica: sensacionTermica,
            humedad: humedad,
            presion: presion,
            velocidadViento: velocidadViento,
            direccionViento: direccionViento,
            salidaSol: salidaSol,
            puestaSol: puestaSol,
            icono: icono
        };
    }

    mostrarMeteorologia(datos){
        const hoy = new Date().toLocaleDateString("es-ES", {
            day: "2-digit", month: "2-digit", year: "numeric"
        });

        const formatoHora = (fechaUTC) => new Date(fechaUTC + "Z")
            .toLocaleTimeString("es-ES", {hour: "2-digit", minute: "2-digit"});

        const encabezado = $("<h3></h3>").text("El tiempo meteorológico hoy (" + hoy + ")");

        const icono = $("<img>").attr({
            src: "https://openweathermap.org/img/wn/" + datos.icono + "@2x.png",
            width: 100,
            height: 100,
            alt: "Icono del tiempo meteorológico actual"
        });

        const lista = $("<ul></ul>");
        lista.append($("<li></li>").text("Temperatura: " + datos.temperatura + " °C"));
        lista.append($("<li></li>").text("Sensación térmica: " + datos.sensacionTermica + " °C"));
        lista.append($("<li></li>").text("Humedad: " + datos.humedad + " %"));
        lista.append($("<li></li>").text("Presión atmosférica: " + datos.presion + " hPa"));
        lista.append($("<li></li>").text("Viento: " + datos.velocidadViento + " m/s, dirección " + datos.direccionViento));
        lista.append($("<li></li>").text("Salida del sol: " + formatoHora(datos.salidaSol)));
        lista.append($("<li></li>").text("Puesta del sol: " + formatoHora(datos.puestaSol)));

        const seccion = $("<section></section>");
        seccion.append(encabezado, icono, lista);

        $("main").append(seccion);
    }

}

const ciudad= new Ciudad("Almuñécar", "España", "almuñequero");
ciudad.rellenarAtributos(27000, {latitud: 36.74, longitud: -3.68});

const section = document.createElement("section");
const h3= document.createElement("h3");

h3.textContent= ciudad.getCiudad() + ", " + ciudad.getPais();
section.appendChild(h3);

section.insertAdjacentHTML("beforeend", ciudad.getInformacionSecundaria());

const encabezadoMeteorologia = document.querySelector("h2");

encabezadoMeteorologia.insertAdjacentElement("afterend", section);

ciudad.escribeCoordenadas();
ciudad.getMeteorologia();

