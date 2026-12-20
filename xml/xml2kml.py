# xml2kml.py
# -*- coding: utf-8 -*-
"""
Genera el archivo KML con la planimetría de una etapa a partir de etapaEsquema.xml

Se leen las coordenadas con expresiones XPath y se escriben con la clase Kml
(puntos <Point> y línea <LineString>)

Colores de los puntos:
    rojo     salida y meta
    verde    puertos de montaña
    azul     sprints
    amarillo puntos anónimos
"""

import sys
import xml.etree.ElementTree as ET


class Kml(object):
    """
    Genera archivo KML con puntos y líneas
    """

    def __init__(self):
        """
        Crea el elemento raíz y el espacio de nombres
        """
        self.raiz = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
        self.doc = ET.SubElement(self.raiz, 'Document')

    def addPlacemark(self, nombre, descripcion, long, lat, alt, modoAltitud, icono):
        """
        Añade un elemento <Placemark> con puntos <Point>
        """
        pm = ET.SubElement(self.doc, 'Placemark')
        ET.SubElement(pm, 'name').text = nombre
        ET.SubElement(pm, 'description').text = descripcion
        punto = ET.SubElement(pm, 'Point')
        ET.SubElement(punto, 'coordinates').text = '{},{},{}'.format(long, lat, alt)
        ET.SubElement(punto, 'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        iconStyle = ET.SubElement(estilo, 'IconStyle')
        ET.SubElement(ET.SubElement(iconStyle, 'Icon'), 'href').text = icono

    def addLineString(self, nombre, extrude, tesela, listaCoordenadas, modoAltitud, color, ancho):
        """
        Añade un elemento <Placemark> con líneas <LineString>
        """
        ET.SubElement(self.doc, 'name').text = nombre
        pm = ET.SubElement(self.doc, 'Placemark')
        ls = ET.SubElement(pm, 'LineString')
        ET.SubElement(ls, 'extrude').text = extrude
        ET.SubElement(ls, 'tessellate').text = tesela
        ET.SubElement(ls, 'coordinates').text = listaCoordenadas
        ET.SubElement(ls, 'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        linea = ET.SubElement(estilo, 'LineStyle')
        ET.SubElement(linea, 'color').text = color
        ET.SubElement(linea, 'width').text = ancho

    def escribir(self, nombreArchivoKML):
        """
        Escribe el archivo KML con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)
        """
        Introduce indentación y saltos de línea
        para generar XML en modo texto
        """
        ET.indent(arbol)
        arbol.write(nombreArchivoKML, encoding='utf-8', xml_declaration=True)

    def ver(self):
        """
        Muestra el archivo KML. Se utiliza para depurar
        """
        print("\nElemento raiz = ", self.raiz.tag)

        if self.raiz.text != None:
            print("Contenido = ", self.raiz.text.strip('\n'))
        else:
            print("Contenido = ", self.raiz.text)

        print("Atributos = ", self.raiz.attrib)

        # Recorrido de los elementos del árbol
        for hijo in self.raiz.findall('.//'):  # Expresión XPath
            print("\nElemento = ", hijo.tag)
            if hijo.text != None:
                print("Contenido = ", hijo.text.strip('\n'))
            else:
                print("Contenido = ", hijo.text)
            print("Atributos = ", hijo.attrib)


class Xml2Kml(object):
    """
    Lee etapaEsquema.xml con expresiones XPath y genera etapa.kml
    """

    ESPACIO = {'u': 'http://www.uniovi.es'}

    ICONO = "http://maps.google.com/mapfiles/kml/paddle/{}-circle.png"
    ROJO = ICONO.format('red')
    VERDE = ICONO.format('grn')
    AZUL = ICONO.format('blu')
    AMARILLO = ICONO.format('ylw')

    def __init__(self, archivoXML="etapaEsquema.xml", archivoKML="etapa.kml"):
        """
        Guarda los nombres de los archivos y crea el objeto Kml
        """
        self.archivoXML = archivoXML
        self.archivoKML = archivoKML
        self.raiz = None
        self.kml = Kml()

    def leerXML(self):
        """
        Lee el archivo XML y genera en memoria el árbol DOM
        """
        try:
            arbol = ET.parse(self.archivoXML)
        except IOError:
            print('No se encuentra el archivo ', self.archivoXML)
            exit()
        except ET.ParseError:
            print("Error procesando en el archivo XML = ", self.archivoXML)
            exit()
        self.raiz = arbol.getroot()

    def texto(self, expresionXPath):
        """
        Devuelve el texto del elemento que indica una expresión XPath
        """
        return self.raiz.find(expresionXPath, self.ESPACIO).text.strip()

    def valor(self, nodo, expresionXPath):
        """
        Devuelve el atributo valor del elemento que indica una expresión XPath
        """
        return nodo.find(expresionXPath, self.ESPACIO).get('valor')

    def coordenadas(self, nodo):
        """
        Devuelve la longitud y la latitud de un elemento con coordenadas
        """
        return self.valor(nodo, 'u:longitud'), self.valor(nodo, 'u:latitud')

    def addPunto(self, nombre, descripcion, nodo, icono):
        """
        Añade un punto al KML y devuelve su cadena de coordenadas
        """
        long, lat = self.coordenadas(nodo)
        self.kml.addPlacemark(nombre, descripcion, long, lat, 0.0,
                              'relativeToGround', icono)
        return '{},{},0.0'.format(long, lat)

    def nombresPorKm(self):
        """
        Los puertos y sprints coinciden en el kilómetro con un punto anónimo.
        Devuelve el nombre del punto anónimo de cada kilómetro
        """
        nombres = {}
        for punto in self.raiz.findall('u:puntosAnonimos/u:puntoAnonimo', self.ESPACIO):
            nombres[float(self.valor(punto, 'u:distanciaDesdeSalida'))] = punto.get('nombrePunto')
        return nombres

    def generarKML(self):
        """
        Añade al KML la salida, la meta, los hitos y los puntos anónimos,
        y la línea que une todos los puntos
        """
        salida = self.raiz.find('u:coordenadasSalida', self.ESPACIO)
        llegada = self.raiz.find('u:coordenadasLlegada', self.ESPACIO)
        nombres = self.nombresPorKm()

        # Se guardan los puntos como (km, coordenadas) para ordenarlos por km
        trazado = []
        usados = set()

        trazado.append((0.0, self.addPunto('Salida: ' + self.texto('u:lugarInicio'),
                                           'Km 0.0', salida, self.ROJO)))

        for puerto in self.raiz.findall('u:hitosImportantes/u:puertoMontana', self.ESPACIO):
            km = float(self.valor(puerto, 'u:distanciaDesdeSalida'))
            nombre = 'Puerto de {} categoría: {}'.format(puerto.get('categoria'), nombres.get(km, ''))
            trazado.append((km, self.addPunto(nombre, 'Km {}'.format(km), puerto, self.VERDE)))
            usados.add(km)

        for sprint in self.raiz.findall('u:hitosImportantes/u:sprint', self.ESPACIO):
            km = float(self.valor(sprint, 'u:distanciaDesdeSalida'))
            nombre = 'Sprint {}: {}'.format(sprint.get('tipo'), nombres.get(km, ''))
            trazado.append((km, self.addPunto(nombre, 'Km {}'.format(km), sprint, self.AZUL)))
            usados.add(km)

        for punto in self.raiz.findall('u:puntosAnonimos/u:puntoAnonimo', self.ESPACIO):
            km = float(self.valor(punto, 'u:distanciaDesdeSalida'))
            # Si coincide con un puerto o un sprint ya está dibujado
            if km not in usados:
                trazado.append((km, self.addPunto(punto.get('nombrePunto'),
                                                  'Km {}'.format(km), punto, self.AMARILLO)))

        longitudEtapa = float(self.texto('u:longitudEtapa'))
        trazado.append((longitudEtapa, self.addPunto('Meta: ' + self.texto('u:lugarFinal'),
                                                     'Km {}'.format(longitudEtapa),
                                                     llegada, self.ROJO)))

        trazado.sort()
        coordenadas = '\n'.join(c for km, c in trazado)
        self.kml.addLineString('Planimetría de la etapa ' + self.texto('u:numeroEtapa'),
                               '1', '1', coordenadas, 'relativeToGround',
                               'ff0000ff', '5')

    def ejecutar(self):
        """
        Lee el XML, genera el KML, lo muestra y lo escribe
        """
        self.leerXML()
        self.generarKML()
        self.kml.ver()
        self.kml.escribir(self.archivoKML)
        print("Creado el archivo: ", self.archivoKML)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    Xml2Kml(*argumentos[:2]).ejecutar()
