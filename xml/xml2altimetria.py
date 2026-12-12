import sys
import xml.etree.ElementTree as ET


class Svg(object):

    ESPACIO_SVG = "http://www.w3.org/2000/svg"
    FUENTE = "Arial Narrow, Arial, Helvetica, sans-serif"

    def __init__(self, ancho, alto, anchoVista=None):
        # ancho y alto definen el sistema de coordenadas (viewBox);
        # anchoVista es el ancho con el que se muestra el SVG en la página.
        anchoVista = anchoVista or ancho
        altoVista = round(anchoVista * alto / ancho, 2)
        self.raiz = ET.Element("svg", xmlns=self.ESPACIO_SVG, version="2.0",
                               width=str(anchoVista), height=str(altoVista),
                               viewBox="0 0 {} {}".format(ancho, alto))

    def addTitle(self, texto):
        ET.SubElement(self.raiz, "title").text = texto

    def addRect(self, x, y, width, height, fill, strokeWidth, stroke):
        ET.SubElement(self.raiz, "rect", x=str(x), y=str(y),
                      width=str(width), height=str(height), fill=fill,
                      **{"stroke-width": str(strokeWidth), "stroke": stroke})

    def addLine(self, x1, y1, x2, y2, stroke, strokeWidth, dash=None):
        atributos = {"stroke-width": str(strokeWidth)}
        if dash:
            atributos["stroke-dasharray"] = dash
        ET.SubElement(self.raiz, "line", x1=str(x1), y1=str(y1),
                      x2=str(x2), y2=str(y2), stroke=stroke, **atributos)

    def addPolyline(self, points, stroke, strokeWidth, fill):
        ET.SubElement(self.raiz, "polyline", points=points, stroke=stroke,
                      fill=fill, **{"stroke-width": str(strokeWidth),
                                    "stroke-linejoin": "round"})

    def addPolygon(self, points, fill, stroke="none", strokeWidth=0):
        ET.SubElement(self.raiz, "polygon", points=points, fill=fill,
                      stroke=stroke, **{"stroke-width": str(strokeWidth),
                                        "stroke-linejoin": "round"})

    def addText(self, texto, x, y, fontSize, fill="#222222", anchor="start",
                weight="normal", rotate=None):
        atributos = {"font-family": self.FUENTE,
                     "font-size": str(fontSize),
                     "font-weight": weight,
                     "text-anchor": anchor}
        if rotate is not None:
            atributos["transform"] = "rotate({} {} {})".format(rotate, x, y)
        ET.SubElement(self.raiz, "text", x=str(x), y=str(y), fill=fill,
                      **atributos).text = texto

    def escribir(self, nombreArchivoSVG):
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(nombreArchivoSVG, encoding="utf-8", xml_declaration=True)


class Xml2Altimetria(object):

    NS = {"u": "http://www.uniovi.es"}

    # Dimensiones del dibujo
    ANCHO = 900
    ALTO = 480
    MARGEN_IZQ = 75
    MARGEN_DER = 75
    MARGEN_INF = 80
    ALTO_PERFIL = 150
    ANCHO_VISTA = 640           # mismo ancho que las fotos, el vídeo y el mapa

    # Criterios para el perfil
    SEPARACION_MINIMA = 24      # píxeles mínimos entre dos etiquetas
    PENDIENTE_MINIMA = 0.02     # 2 % para considerar que una subida empieza

    # Colores, tomados del perfil oficial
    COLOR_PERFIL = "#e63e29"
    COLOR_SUBIDA = "#a62e1b"
    COLOR_LINEA = "#777777"
    COLOR_SALIDA = "#4cb4e2"
    COLOR_META = "#e63e29"
    COLOR_PUERTO = "#c070b0"
    COLOR_SPRINT = "#d8e04c"

    CATEGORIAS = {"especial": "E", "primera": "1", "segunda": "2",
                  "tercera": "3", "cuarta": "4"}

    def __init__(self, archivoXML="etapaEsquema.xml", archivoSVG="altimetria.svg"):
        self.archivoXML = archivoXML
        self.archivoSVG = archivoSVG
        self.raiz = None
        self.svg = None
        self.puntos = {}
        self.perfil = []
        self.etiquetas = []
        self.subidas = []
        self.longitud = 0.0
        self.altitudMaxima = 0.0
        self.techo = 0

    # ------------------------------------------------------------ lectura XML
    def leerXML(self):
        try:
            arbol = ET.parse(self.archivoXML)
        except FileNotFoundError:
            print("No se encuentra el archivo:", self.archivoXML)
            sys.exit(1)
        except ET.ParseError as error:
            print("El archivo XML no está bien formado:", error)
            sys.exit(1)
        self.raiz = arbol.getroot()

    def texto(self, expresion):
        elemento = self.raiz.find(expresion, self.NS)
        return elemento.text.strip() if elemento is not None and elemento.text else ""

    def valor(self, nodo, expresion):
        return float(nodo.find(expresion, self.NS).get("valor"))

    # --------------------------------------------- construcción de los puntos
    # Cada punto se identifica por su kilómetro. Si un hito (puerto o sprint)
    # coincide con un punto anónimo, se fusionan en un solo vértice del perfil:
    # se conserva el nombre y la altitud del punto anónimo, y el tipo del hito.
    def clave(self, km):
        return round(km, 1)

    def anadirHito(self, km, alt, nombre, tipo, categoria=None):
        self.puntos[self.clave(km)] = {"km": km, "alt": alt, "nombre": nombre,
                                       "tipo": tipo, "categoria": categoria}

    def anadirAnonimo(self, km, alt, nombre):
        existente = self.puntos.get(self.clave(km))
        if existente is None:
            self.puntos[self.clave(km)] = {"km": km, "alt": alt, "nombre": nombre,
                                           "tipo": "anonimo", "categoria": None}
        else:
            existente["alt"] = alt
            existente["nombre"] = nombre

    def anadirExtremo(self, km, alt, nombre, tipo):
        self.puntos[self.clave(km)] = {"km": km, "alt": alt, "nombre": nombre,
                                       "tipo": tipo, "categoria": None}

    def extraerDatos(self):
        self.longitud = float(self.texto("u:longitudEtapa"))

        for puerto in self.raiz.findall("u:hitosImportantes/u:puertoMontana", self.NS):
            categoria = puerto.get("categoria")
            self.anadirHito(self.valor(puerto, "u:distanciaDesdeSalida"),
                            self.valor(puerto, "u:altitud"),
                            "Puerto de {} categoría".format(categoria),
                            "puerto", categoria)

        for sprint in self.raiz.findall("u:hitosImportantes/u:sprint", self.NS):
            self.anadirHito(self.valor(sprint, "u:distanciaDesdeSalida"),
                            self.valor(sprint, "u:altitud"),
                            "Sprint " + sprint.get("tipo"), "sprint")

        for punto in self.raiz.findall("u:puntosAnonimos/u:puntoAnonimo", self.NS):
            self.anadirAnonimo(self.valor(punto, "u:distanciaDesdeSalida"),
                               self.valor(punto, "u:altitud"),
                               punto.get("nombrePunto"))

        salida = self.raiz.find("u:coordenadasSalida", self.NS)
        llegada = self.raiz.find("u:coordenadasLlegada", self.NS)
        self.anadirExtremo(0.0, self.valor(salida, "u:altitud"),
                           self.texto("u:lugarInicio"), "salida")
        self.anadirExtremo(self.longitud, self.valor(llegada, "u:altitud"),
                           self.texto("u:lugarFinal"), "llegada")

        self.perfil = [self.puntos[k] for k in sorted(self.puntos)]
        self.altitudMaxima = max(p["alt"] for p in self.perfil)
        self.techo = (int(self.altitudMaxima // 200) + 1) * 200

    # -------------------------------------------------------------- escalas
    def yBase(self):
        return self.ALTO - self.MARGEN_INF

    def escalaX(self, km):
        ancho = self.ANCHO - self.MARGEN_IZQ - self.MARGEN_DER
        return self.MARGEN_IZQ + km / self.longitud * ancho

    def escalaY(self, alt):
        return self.yBase() - alt / self.techo * self.ALTO_PERFIL

    def yInsignias(self):
        return self.yBase() - self.ALTO_PERFIL - 30

    # --------------------------------------- análisis: subidas y etiquetas
    def pendiente(self, a, b):
        return (b["alt"] - a["alt"]) / ((b["km"] - a["km"]) * 1000)

    def calcularSubidas(self):
        # Una subida va desde el último punto en el que el terreno empieza a
        # subir con pendiente apreciable hasta la cima del puerto.
        for cima, punto in enumerate(self.perfil):
            if punto["tipo"] != "puerto":
                continue
            pie = cima
            while pie > 0 and self.pendiente(self.perfil[pie - 1],
                                             self.perfil[pie]) >= self.PENDIENTE_MINIMA:
                pie -= 1
            if pie < cima:
                self.subidas.append((pie, cima))

    def criterioAltitud(self, punto):
        return -punto["alt"]

    def seleccionarEtiquetas(self):
        # Salida, meta, puertos y sprints siempre llevan etiqueta. Del resto
        # se eligen los más altos que no se solapen con una etiqueta ya puesta.
        elegidos = [p for p in self.perfil if p["tipo"] != "anonimo"]
        anonimos = sorted((p for p in self.perfil if p["tipo"] == "anonimo"),
                          key=self.criterioAltitud)
        for candidato in anonimos:
            x = self.escalaX(candidato["km"])
            if all(abs(x - self.escalaX(e["km"])) >= self.SEPARACION_MINIMA
                   for e in elegidos):
                elegidos.append(candidato)
        self.etiquetas = sorted(elegidos, key=self.criterioKm)

    def criterioKm(self, punto):
        return punto["km"]

    # --------------------------------------------------------------- dibujo
    def dibujarEjes(self):
        izq = self.MARGEN_IZQ
        der = self.ANCHO - self.MARGEN_DER
        base = self.yBase()

        self.svg.addRect(0, 0, self.ANCHO, self.ALTO, "#ffffff", 0, "none")

        for alt in range(200, self.techo + 1, 200):
            self.svg.addText(str(alt), izq - 8, self.escalaY(alt) + 3, 9,
                             fill="#555555", anchor="end")

        self.svg.addLine(izq, base, der, base, "#333333", 1)
        for punto in self.etiquetas:
            x = self.escalaX(punto["km"])
            self.svg.addLine(x, base, x, base + 5, "#333333", 1)
            self.svg.addText("{:g}".format(punto["km"]), x, base + 18, 10,
                             fill="#222222", anchor="middle", weight="bold")
        self.svg.addText("km", der + 18, base + 18, 10, fill="#222222",
                         weight="bold")

    def verticesPerfil(self, desde, hasta):
        return ["{:.1f},{:.1f}".format(self.escalaX(p["km"]), self.escalaY(p["alt"]))
                for p in self.perfil[desde:hasta + 1]]

    def cerrarSuelo(self, vertices, desde, hasta):
        base = self.yBase()
        return vertices + ["{:.1f},{:.1f}".format(self.escalaX(self.perfil[hasta]["km"]), base),
                           "{:.1f},{:.1f}".format(self.escalaX(self.perfil[desde]["km"]), base)]

    def dibujarPerfil(self):
        ultimo = len(self.perfil) - 1
        puntos = self.cerrarSuelo(self.verticesPerfil(0, ultimo), 0, ultimo)
        self.svg.addPolygon(" ".join(puntos), self.COLOR_PERFIL)

        for pie, cima in self.subidas:
            puntos = self.cerrarSuelo(self.verticesPerfil(pie, cima), pie, cima)
            self.svg.addPolygon(" ".join(puntos), self.COLOR_SUBIDA)

    def insignia(self, punto):
        # Devuelve (texto, color de relleno, color del texto) o None
        tipo = punto["tipo"]
        if tipo == "salida":
            return "S", self.COLOR_SALIDA, "#ffffff"
        if tipo == "llegada":
            return "M", self.COLOR_META, "#ffffff"
        if tipo == "puerto":
            return self.CATEGORIAS.get(punto["categoria"], "?"), self.COLOR_PUERTO, "#ffffff"
        if tipo == "sprint":
            return "SP", self.COLOR_SPRINT, "#222222"
        return None

    def dibujarEscudo(self, x, y, texto, relleno, colorTexto):
        vertices = ["{:.1f},{:.1f}".format(x + dx, y + dy)
                    for dx, dy in ((-11, -13), (11, -13), (11, 7), (0, 16), (-11, 7))]
        self.svg.addPolygon(" ".join(vertices), relleno, "#ffffff", 1)
        tamano = 10 if len(texto) > 1 else 13
        self.svg.addText(texto, x, y + 4, tamano, fill=colorTexto,
                         anchor="middle", weight="bold")

    def dibujarEtiquetas(self):
        yInsignia = self.yInsignias()
        for punto in self.etiquetas:
            x = self.escalaX(punto["km"])
            y = self.escalaY(punto["alt"])
            insignia = self.insignia(punto)
            nombre = "{} / {:g} m".format(punto["nombre"], punto["alt"])

            if insignia is None:
                inicioTexto = yInsignia + 16
                self.svg.addLine(x, y, x, inicioTexto, self.COLOR_LINEA, 0.8)
                self.svg.addText(nombre, x + 13, inicioTexto, 11, rotate=-90)
                continue

            self.svg.addLine(x, y, x, yInsignia + 12, self.COLOR_LINEA, 0.8)
            self.dibujarEscudo(x, yInsignia, *insignia)
            if punto["tipo"] not in ("salida", "llegada"):
                self.svg.addText(nombre, x + 13, yInsignia - 20, 11, rotate=-90)

    def dibujarExtremos(self):
        # Nombre del lugar de salida y de meta en los laterales, en vertical
        centro = self.yBase() - 95
        salida, llegada = self.perfil[0], self.perfil[-1]
        self.svg.addText("{} / {:g} m".format(salida["nombre"].upper(), salida["alt"]),
                         self.MARGEN_IZQ - 38, centro, 17, anchor="middle",
                         weight="bold", rotate=-90)
        self.svg.addText("{} / {:g} m".format(llegada["nombre"].upper(), llegada["alt"]),
                         self.ANCHO - self.MARGEN_DER + 38, centro, 17,
                         anchor="middle", weight="bold", rotate=-90)

    def dibujarDesnivel(self):
        desnivel = "{:,}".format(int(float(self.texto("u:desnivel")))).replace(",", ".")
        centro = self.ANCHO / 2
        y = self.ALTO - 22
        self.svg.addText("Desnivel positivo:", centro, y, 15, anchor="end",
                         weight="bold")
        self.svg.addText(desnivel + " m", centro + 5, y, 15)

    def generarSVG(self):
        self.svg = Svg(self.ANCHO, self.ALTO, self.ANCHO_VISTA)
        self.svg.addTitle("Altimetría de la etapa {}: {}".format(
            self.texto("u:numeroEtapa"), self.texto("u:nombreEtapa")))
        self.calcularSubidas()
        self.seleccionarEtiquetas()
        self.dibujarEjes()
        self.dibujarPerfil()
        self.dibujarEtiquetas()
        self.dibujarExtremos()
        self.dibujarDesnivel()

    def ejecutar(self):
        self.leerXML()
        self.extraerDatos()
        self.generarSVG()
        self.svg.escribir(self.archivoSVG)
        print("Creado el archivo:", self.archivoSVG)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    Xml2Altimetria(*argumentos[:2]).ejecutar()
