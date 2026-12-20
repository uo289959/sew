# xml2altimetria.py
# -*- coding: utf-8 -*-
"""
Genera el archivo SVG con la altimetría de una etapa a partir de etapaEsquema.xml

Se leen los datos con expresiones XPath y se escriben con la clase Svg
(rectángulos, círculos, líneas, polilíneas y texto)
"""

import sys
import xml.etree.ElementTree as ET


class Svg(object):
    """
    Genera archivos SVG con rectángulos, círculos, líneas, polilíneas y texto
    """

    def __init__(self, ancho, alto):
        """
        Crea el elemento raíz, el espacio de nombres, la versión y el tamaño
        """
        self.raiz = ET.Element('svg', xmlns="http://www.w3.org/2000/svg", version="2.0",
                               width=str(ancho), height=str(alto))

    def addRect(self, x, y, width, height, fill, strokeWidth, stroke):
        """
        Añade un elemento rect
        """
        ET.SubElement(self.raiz, 'rect',
                      x=str(x),
                      y=str(y),
                      width=str(width),
                      height=str(height),
                      fill=fill,
                      **{'stroke-width': str(strokeWidth)},
                      stroke=stroke)

    def addCircle(self, cx, cy, r, fill):
        """
        Añade un elemento circle
        """
        ET.SubElement(self.raiz, 'circle',
                      cx=str(cx),
                      cy=str(cy),
                      r=str(r),
                      fill=fill)

    def addLine(self, x1, y1, x2, y2, stroke, strokeWidth):
        """
        Añade un elemento line
        """
        ET.SubElement(self.raiz, 'line',
                      x1=str(x1),
                      y1=str(y1),
                      x2=str(x2),
                      y2=str(y2),
                      stroke=stroke,
                      **{'stroke-width': str(strokeWidth)})

    def addPolyline(self, points, stroke, strokeWidth, fill):
        """
        Añade un elemento polyline
        """
        ET.SubElement(self.raiz, 'polyline',
                      points=points,
                      stroke=stroke,
                      **{'stroke-width': str(strokeWidth)},
                      fill=fill)

    def addText(self, texto, x, y, fontFamily, fontSize, style):
        """
        Añade un elemento texto
        """
        ET.SubElement(self.raiz, 'text',
                      x=str(x),
                      y=str(y),
                      **{'font-family': fontFamily, 'font-size': str(fontSize)},
                      style=style).text = texto

    def escribir(self, nombreArchivoSVG):
        """
        Escribe el archivo SVG con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)

        """
        Introduce indentación y saltos de línea
        para generar XML en modo texto
        """
        ET.indent(arbol)

        arbol.write(nombreArchivoSVG,
                    encoding='utf-8',
                    xml_declaration=True
                    )

    def ver(self):
        """
        Muestra el archivo SVG. Se utiliza para depurar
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


class Xml2Altimetria(object):
    """
    Lee etapaEsquema.xml con expresiones XPath y genera altimetria.svg
    """

    ESPACIO = {'u': 'http://www.uniovi.es'}

    # Dimensiones del dibujo (el mismo ancho que las fotos y el vídeo de la web)
    ANCHO = 640
    ALTO = 352
    MARGEN_IZQ = 50
    MARGEN_DER = 50
    BASE = 295                  # y del suelo (altitud 0)
    ALTO_PERFIL = 115           # píxeles que ocupa la altitud máxima del eje
    TOPE_ETIQUETAS = 12         # y donde empiezan los textos verticales
    Y_INSIGNIA = 162            # y de los círculos de salida, meta, puertos y sprint

    SEPARACION_MINIMA = 11      # píxeles mínimos entre dos etiquetas
    PENDIENTE_MINIMA = 0.02     # 2 % para considerar que empieza una subida

    FUENTE = 'Arial'
    VERTICAL = 'writing-mode: tb; glyph-orientation-vertical: 0;'

    COLOR_PERFIL = '#e63e29'
    COLOR_SUBIDA = '#a62e1b'
    COLOR_LINEA = '#777777'
    COLOR_SALIDA = '#4cb4e2'
    COLOR_META = '#e63e29'
    COLOR_PUERTO = '#c070b0'
    COLOR_SPRINT = '#d8e04c'

    CATEGORIAS = {'especial': 'E', 'primera': '1', 'segunda': '2',
                  'tercera': '3', 'cuarta': '4', 'bonificado': 'B'}

    def __init__(self, archivoXML="etapaEsquema.xml", archivoSVG="altimetria.svg"):
        """
        Guarda los nombres de los archivos y crea el objeto Svg
        """
        self.archivoXML = archivoXML
        self.archivoSVG = archivoSVG
        self.raiz = None
        self.svg = Svg(self.ANCHO, self.ALTO)
        self.puntos = {}
        self.perfil = []
        self.etiquetas = []
        self.subidas = []
        self.longitud = 0.0
        self.techo = 0

    # ------------------------------------------------------------ lectura XML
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
        return float(nodo.find(expresionXPath, self.ESPACIO).get('valor'))

    # --------------------------------------------- construcción de los puntos
    # Cada punto se identifica por su kilómetro. Un puerto o un sprint coincide
    # en el kilómetro con un punto anónimo: se dibuja un solo vértice con el
    # nombre y la altitud del punto anónimo y el tipo del puerto o del sprint
    def clave(self, km):
        return round(km, 1)

    def anadirHito(self, km, alt, nombre, tipo, categoria=None):
        self.puntos[self.clave(km)] = {'km': km, 'alt': alt, 'nombre': nombre,
                                       'tipo': tipo, 'categoria': categoria}

    def anadirAnonimo(self, km, alt, nombre):
        existente = self.puntos.get(self.clave(km))
        if existente is None:
            self.puntos[self.clave(km)] = {'km': km, 'alt': alt, 'nombre': nombre,
                                           'tipo': 'anonimo', 'categoria': None}
        else:
            existente['alt'] = alt
            existente['nombre'] = nombre

    def extraerDatos(self):
        """
        Extrae del árbol DOM, con expresiones XPath, los puntos de la etapa
        """
        self.longitud = float(self.texto('u:longitudEtapa'))

        for puerto in self.raiz.findall('u:hitosImportantes/u:puertoMontana', self.ESPACIO):
            categoria = puerto.get('categoria')
            self.anadirHito(self.valor(puerto, 'u:distanciaDesdeSalida'),
                            self.valor(puerto, 'u:altitud'),
                            'Puerto de {} categoría'.format(categoria),
                            'puerto', categoria)

        for sprint in self.raiz.findall('u:hitosImportantes/u:sprint', self.ESPACIO):
            self.anadirHito(self.valor(sprint, 'u:distanciaDesdeSalida'),
                            self.valor(sprint, 'u:altitud'),
                            'Sprint ' + sprint.get('tipo'), 'sprint')

        for punto in self.raiz.findall('u:puntosAnonimos/u:puntoAnonimo', self.ESPACIO):
            self.anadirAnonimo(self.valor(punto, 'u:distanciaDesdeSalida'),
                               self.valor(punto, 'u:altitud'),
                               punto.get('nombrePunto'))

        salida = self.raiz.find('u:coordenadasSalida', self.ESPACIO)
        llegada = self.raiz.find('u:coordenadasLlegada', self.ESPACIO)
        self.puntos[self.clave(0.0)] = {'km': 0.0, 'alt': self.valor(salida, 'u:altitud'),
                                        'nombre': self.texto('u:lugarInicio'),
                                        'tipo': 'salida', 'categoria': None}
        self.puntos[self.clave(self.longitud)] = {'km': self.longitud,
                                                  'alt': self.valor(llegada, 'u:altitud'),
                                                  'nombre': self.texto('u:lugarFinal'),
                                                  'tipo': 'llegada', 'categoria': None}

        self.perfil = [self.puntos[k] for k in sorted(self.puntos)]
        altitudMaxima = max(p['alt'] for p in self.perfil)
        self.techo = (int(altitudMaxima // 200) + 1) * 200

    # -------------------------------------------------------------- escalas
    def escalaX(self, km):
        ancho = self.ANCHO - self.MARGEN_IZQ - self.MARGEN_DER
        return self.MARGEN_IZQ + km / self.longitud * ancho

    def escalaY(self, alt):
        return self.BASE - alt / self.techo * self.ALTO_PERFIL

    # --------------------------------------- análisis: subidas y etiquetas
    def pendiente(self, a, b):
        return (b['alt'] - a['alt']) / ((b['km'] - a['km']) * 1000)

    def calcularSubidas(self):
        """
        Una subida va desde el último punto en el que el terreno sube con
        pendiente apreciable hasta la cima del puerto
        """
        for cima, punto in enumerate(self.perfil):
            if punto['tipo'] != 'puerto':
                continue
            pie = cima
            while pie > 0 and self.pendiente(self.perfil[pie - 1],
                                             self.perfil[pie]) >= self.PENDIENTE_MINIMA:
                pie -= 1
            if pie < cima:
                self.subidas.append((pie, cima))

    def criterioAltitud(self, punto):
        return -punto['alt']

    def criterioKm(self, punto):
        return punto['km']

    def seleccionarEtiquetas(self):
        """
        Salida, meta, puertos y sprints siempre llevan etiqueta. Del resto se
        eligen los más altos que no se solapen con una etiqueta ya puesta
        """
        elegidos = [p for p in self.perfil if p['tipo'] != 'anonimo']
        anonimos = sorted((p for p in self.perfil if p['tipo'] == 'anonimo'),
                          key=self.criterioAltitud)
        for candidato in anonimos:
            x = self.escalaX(candidato['km'])
            if all(abs(x - self.escalaX(e['km'])) >= self.SEPARACION_MINIMA
                   for e in elegidos):
                elegidos.append(candidato)
        self.etiquetas = sorted(elegidos, key=self.criterioKm)

    # --------------------------------------------------------------- dibujo
    def anchoTexto(self, texto, fontSize):
        """
        Anchura aproximada de un texto horizontal (para centrarlo o alinearlo)
        """
        return len(texto) * fontSize * 0.5

    def dibujarEjes(self):
        izq = self.MARGEN_IZQ
        der = self.ANCHO - self.MARGEN_DER

        self.svg.addRect(0, 0, self.ANCHO, self.ALTO, 'white', 0, 'white')

        for alt in range(200, self.techo + 1, 200):
            texto = str(alt)
            self.svg.addText(texto, izq - 5 - self.anchoTexto(texto, 7),
                             self.escalaY(alt) + 2.5, self.FUENTE, 7,
                             'fill: #555555;')

        self.svg.addLine(izq, self.BASE, der, self.BASE, '#333333', 1)
        for punto in self.etiquetas:
            x = self.escalaX(punto['km'])
            self.svg.addLine(x, self.BASE, x, self.BASE + 4, '#333333', 1)
            self.svg.addText('{:g}'.format(punto['km']), x, self.BASE + 6,
                             self.FUENTE, 8,
                             'fill: #222222; font-weight: bold; ' + self.VERTICAL)
        self.svg.addText('km', der + 6, self.BASE + 12, self.FUENTE, 8,
                         'fill: #222222; font-weight: bold;')

    def vertices(self, desde, hasta):
        return ['{:.1f},{:.1f}'.format(self.escalaX(p['km']), self.escalaY(p['alt']))
                for p in self.perfil[desde:hasta + 1]]

    def cerrarSuelo(self, vertices, desde, hasta):
        """
        Cierra la polilínea por el suelo, como en polilinea-texto.svg
        """
        primero = vertices[0].split(',')[0]
        ultimo = vertices[-1].split(',')[0]
        return vertices + ['{},{}'.format(ultimo, self.BASE),
                           '{},{}'.format(primero, self.BASE), vertices[0]]

    def dibujarPerfil(self):
        ultimo = len(self.perfil) - 1
        puntos = self.cerrarSuelo(self.vertices(0, ultimo), 0, ultimo)
        self.svg.addPolyline(' '.join(puntos), self.COLOR_PERFIL, 1, self.COLOR_PERFIL)

        for pie, cima in self.subidas:
            puntos = self.cerrarSuelo(self.vertices(pie, cima), pie, cima)
            self.svg.addPolyline(' '.join(puntos), self.COLOR_SUBIDA, 1, self.COLOR_SUBIDA)

    def insignia(self, punto):
        """
        Devuelve (texto, color del círculo, color del texto) o None
        """
        tipo = punto['tipo']
        if tipo == 'salida':
            return 'S', self.COLOR_SALIDA, 'white'
        if tipo == 'llegada':
            return 'M', self.COLOR_META, 'white'
        if tipo == 'puerto':
            return self.CATEGORIAS.get(punto['categoria'], '?'), self.COLOR_PUERTO, 'white'
        if tipo == 'sprint':
            return 'SP', self.COLOR_SPRINT, '#222222'
        return None

    def dibujarEtiquetas(self):
        for punto in self.etiquetas:
            x = self.escalaX(punto['km'])
            y = self.escalaY(punto['alt'])
            nombre = '{} / {:g} m'.format(punto['nombre'], punto['alt'])
            insignia = self.insignia(punto)

            self.svg.addLine(x, y, x, self.TOPE_ETIQUETAS, self.COLOR_LINEA, 0.6)
            if punto['tipo'] not in ('salida', 'llegada'):
                self.svg.addText(nombre, x + 6, self.TOPE_ETIQUETAS, self.FUENTE, 8,
                                 'fill: #222222; ' + self.VERTICAL)
            if insignia is not None:
                texto, relleno, colorTexto = insignia
                self.svg.addCircle(x, self.Y_INSIGNIA, 8, relleno)
                self.svg.addText(texto, x - self.anchoTexto(texto, 9) / 2,
                                 self.Y_INSIGNIA + 3.3, self.FUENTE, 9,
                                 'fill: {}; font-weight: bold;'.format(colorTexto))

    def dibujarExtremos(self):
        """
        Nombre del lugar de salida y de meta en los laterales, en vertical
        """
        salida, llegada = self.perfil[0], self.perfil[-1]
        textoSalida = '{} / {:g} m'.format(salida['nombre'].upper(), salida['alt'])
        textoLlegada = '{} / {:g} m'.format(llegada['nombre'].upper(), llegada['alt'])
        self.svg.addText(textoSalida, self.MARGEN_IZQ - 30, self.BASE - 150, self.FUENTE, 11,
                         'fill: #222222; font-weight: bold; ' + self.VERTICAL)
        self.svg.addText(textoLlegada, self.ANCHO - self.MARGEN_DER + 30, self.BASE - 150,
                         self.FUENTE, 11, 'fill: #222222; font-weight: bold; ' + self.VERTICAL)

    def dibujarDesnivel(self):
        desnivel = '{:,}'.format(int(float(self.texto('u:desnivel')))).replace(',', '.')
        titulo = 'Desnivel positivo:'
        valor = desnivel + ' m'
        total = self.anchoTexto(titulo, 11) + 4 + self.anchoTexto(valor, 11)
        x = (self.ANCHO - total) / 2
        y = self.ALTO - 10
        self.svg.addText(titulo, x, y, self.FUENTE, 11, 'fill: #222222; font-weight: bold;')
        self.svg.addText(valor, x + self.anchoTexto(titulo, 11) + 4, y, self.FUENTE, 11,
                         'fill: #222222;')

    def generarSVG(self):
        self.calcularSubidas()
        self.seleccionarEtiquetas()
        self.dibujarEjes()
        self.dibujarPerfil()
        self.dibujarEtiquetas()
        self.dibujarExtremos()
        self.dibujarDesnivel()

    def ejecutar(self):
        """
        Lee el XML, genera el SVG, lo muestra y lo escribe
        """
        self.leerXML()
        self.extraerDatos()
        self.generarSVG()
        self.svg.ver()
        self.svg.escribir(self.archivoSVG)
        print("Creado el archivo: ", self.archivoSVG)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    Xml2Altimetria(*argumentos[:2]).ejecutar()
