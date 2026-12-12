import sys
import xml.etree.ElementTree as ET


class Kml(object):

    ESPACIO_KML = "http://www.opengis.net/kml/2.2"
    URL_ICONO = "http://maps.google.com/mapfiles/kml/paddle/{}-circle.png"

    ESTILOS = {
        "rojo": ("red", "ff0000ff"),
        "verde": ("grn", "ff00ff00"),
        "azul": ("blu", "ffff0000"),
        "amarillo": ("ylw", "ff00ffff"),
    }

    def __init__(self, nombreDocumento):
        self.raiz = ET.Element("kml", xmlns=self.ESPACIO_KML)
        self.doc = ET.SubElement(self.raiz, "Document")
        ET.SubElement(self.doc, "name").text = nombreDocumento
        self.__crearEstilos()

    def __crearEstilos(self):
        for idEstilo, (icono, _) in self.ESTILOS.items():
            estilo = ET.SubElement(self.doc, "Style", id=idEstilo)
            iconStyle = ET.SubElement(estilo, "IconStyle")
            ET.SubElement(iconStyle, "scale").text = "1.1"
            icon = ET.SubElement(iconStyle, "Icon")
            ET.SubElement(icon, "href").text = self.URL_ICONO.format(icono)

    def addPlacemark(self, nombre, descripcion, long, lat, alt, estilo,
                     modoAltitud="clampToGround"):
        pm = ET.SubElement(self.doc, "Placemark")
        ET.SubElement(pm, "name").text = nombre
        ET.SubElement(pm, "description").text = descripcion
        ET.SubElement(pm, "styleUrl").text = "#" + estilo
        punto = ET.SubElement(pm, "Point")
        ET.SubElement(punto, "coordinates").text = "{},{},{}".format(long, lat, alt)
        ET.SubElement(punto, "altitudeMode").text = modoAltitud

    def addLineString(self, nombre, listaCoordenadas, color, ancho,
                      modoAltitud="clampToGround"):
        pm = ET.SubElement(self.doc, "Placemark")
        ET.SubElement(pm, "name").text = nombre
        estilo = ET.SubElement(pm, "Style")
        linea = ET.SubElement(estilo, "LineStyle")
        ET.SubElement(linea, "color").text = color
        ET.SubElement(linea, "width").text = str(ancho)
        ls = ET.SubElement(pm, "LineString")
        ET.SubElement(ls, "tessellate").text = "1"
        ET.SubElement(ls, "altitudeMode").text = modoAltitud
        ET.SubElement(ls, "coordinates").text = "\n".join(listaCoordenadas)

    def escribir(self, nombreArchivoKML):
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(nombreArchivoKML, encoding="utf-8", xml_declaration=True)


class Xml2Kml(object):

    NS = {"u": "http://www.uniovi.es"}

    def __init__(self, archivoXML="etapaEsquema.xml", archivoKML="etapa.kml"):
        self.archivoXML = archivoXML
        self.archivoKML = archivoKML
        self.raiz = None
        self.kml = None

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

    def texto(self, expresion, nodo=None):
        nodo = self.raiz if nodo is None else nodo
        elemento = nodo.find(expresion, self.NS)
        return elemento.text.strip() if elemento is not None and elemento.text else ""

    def coordenadas(self, nodo):
        lon = nodo.find("u:longitud", self.NS).get("valor")
        lat = nodo.find("u:latitud", self.NS).get("valor")
        alt = nodo.find("u:altitud", self.NS).get("valor")
        return lon, lat, alt

    def distancia(self, nodo):
        elemento = nodo.find("u:distanciaDesdeSalida", self.NS)
        return float(elemento.get("valor")) if elemento is not None else 0.0

    def cadena(self, coords):
        return "{},{},{}".format(*coords)

    def añadirSalidaYMeta(self):
        salida = self.raiz.find("u:coordenadasSalida", self.NS)
        llegada = self.raiz.find("u:coordenadasLlegada", self.NS)
        cSalida, cLlegada = self.coordenadas(salida), self.coordenadas(llegada)

        self.kml.addPlacemark("Salida: " + self.texto("u:lugarInicio"),
                              "Punto de salida de la etapa", *cSalida, "rojo")
        self.kml.addPlacemark("Meta: " + self.texto("u:lugarFinal"),
                              "Punto de meta de la etapa", *cLlegada, "rojo")
        return cSalida, cLlegada

    def añadirPuertos(self):
        for puerto in self.raiz.findall("u:hitosImportantes/u:puertoMontana", self.NS):
            categoria = puerto.get("categoria")
            km = self.distancia(puerto)
            self.kml.addPlacemark("Puerto de {} categoría".format(categoria),
                                  "Km {} desde la salida".format(km),
                                  *self.coordenadas(puerto), "verde")

    def añadirSprints(self):
        for sprint in self.raiz.findall("u:hitosImportantes/u:sprint", self.NS):
            km = self.distancia(sprint)
            self.kml.addPlacemark("Sprint {}".format(sprint.get("tipo")),
                                  "Km {} desde la salida".format(km),
                                  *self.coordenadas(sprint), "azul")

    def añadirPuntosAnonimos(self):
        puntos = self.raiz.findall("u:puntosAnonimos/u:puntoAnonimo", self.NS)
        puntos.sort(key=self.distancia)
        listaCoordenadas = []
        for punto in puntos:
            coords = self.coordenadas(punto)
            self.kml.addPlacemark(punto.get("nombrePunto"),
                                  "Km {} desde la salida".format(self.distancia(punto)),
                                  *coords, "amarillo")
            listaCoordenadas.append(self.cadena(coords))
        return listaCoordenadas

    def generarKML(self):
        nombre = "Etapa {}: {}".format(self.texto("u:numeroEtapa"),
                                       self.texto("u:nombreEtapa"))
        self.kml = Kml(nombre)

        cSalida, cLlegada = self.añadirSalidaYMeta()
        self.añadirPuertos()
        self.añadirSprints()
        anonimos = self.añadirPuntosAnonimos()

        trazado = [self.cadena(cSalida)] + anonimos + [self.cadena(cLlegada)]
        self.kml.addLineString("Planimetría " + nombre, trazado, "ff0000ff", 4)

    def ejecutar(self):
        self.leerXML()
        self.generarKML()
        self.kml.escribir(self.archivoKML)
        print("Creado el archivo:", self.archivoKML)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    Xml2Kml(*argumentos[:2]).ejecutar()