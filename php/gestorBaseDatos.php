<?php
/*
 * Clase GestorBaseDatos - Capa de Modelo y Persistencia (LaVuelta2026)
 * 
 * Gestiona la conexión con el servidor MySQL, la creación y mantenimiento de la
 * base de datos en Tercera Forma Normal (3FN), la importación de datos desde
 * ficheros heterogéneos (SQL, CSV, JSON y XML), la extracción web mediante scraping
 * y las consultas SQL necesarias para generar las clasificaciones oficiales de LaVuelta 2026.
 *
 * v1 - Jaime Solís Martínez 
 * v2 - B. Cristina Pelayo García-Bustelo
 */

declare(strict_types=1);
require_once 'scraper.php';

class GestorBaseDatos
{
    /* URL base que contiene las clasificaciones para usar en el scraper */
    private string $urlBaseEtapa = "https://www.lavuelta.es/es/clasificaciones/etapa-";

    private string $server;
    private string $username;
    private string $password;
    private string $database;

    public function __construct()
    {
        $this->server = "localhost";
        $this->username = "DBUSERSEW";
        $this->password = "DBPSWDSEW";
        $this->database = "lavuelta2026";
        mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    }
    
    /* Establece una conexión con el servidor de bases de datos MySQL */
    private function conectarServidor(): mysqli
    {
        try {
            return new mysqli($this->server, $this->username, $this->password);
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con el servidor de base de datos: " . $e->getMessage());
        }
    }   

    /* Establece una conexión con la base de datos */
    private function conectarBaseDatos(): mysqli
    {
        try {
            $conexion = new mysqli($this->server, $this->username, $this->password, $this->database);
            $conexion->set_charset("utf8mb4"); /* Codificación de caracteres para nombres con tildes */
            return $conexion;
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con la base de datos '{$this->database}': " . $e->getMessage());
        }
    }

    /* Lee y valida el contenido de un archivo .sql ubicado en la carpeta scripts-SQL */
    private function leerScriptSQL(string $nombreScript): string
    {
        $ruta = __DIR__ . "/scripts-SQL/" . $nombreScript;

        if (!file_exists($ruta)) {
            throw new Exception("No se encuentra el archivo '$ruta'.");
        }

        $contenido = file_get_contents($ruta);
        if ($contenido === false) {
            throw new Exception("No se pudo leer el contenido de '$ruta'.");
        }

        return $contenido;
    }

    /* Crea la base de datos y todas sus tablas ejecutando el script SQL inicial */
    public function crearBaseDatos(): string
    {
        $conexion = null;

        try {
            $script = $this->leerScriptSQL("crearBD-Lavuelta2026.sql");
            $conexion = $this->conectarServidor();

            $conexion->multi_query($script);

            do {
                $resultado = $conexion->store_result();
                if ($resultado) {
                    $resultado->free();
                }
            } while ($conexion->more_results() && $conexion->next_result());

            return "Base de datos creada correctamente.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al crear la base de datos: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al crear la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Elimina por completo la base de datos (estructura y datos) ejecutando el script SQL de borrado */
    public function borrarBaseDatos(): string
    {
        $conexion = null;

        try {
            $script = $this->leerScriptSQL("borrarBD-Lavuelta2026.sql");
            $conexion = $this->conectarServidor();

            $conexion->query($script);

            return "Base de datos eliminada correctamente.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al borrar la base de datos: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al borrar la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }
    
    /* Vacía el contenido de todas las tablas ejecutando el script SQL de reinicialización */
    public function inicializarBaseDatos(): string
    {
        $conexion = null;

        try {
            $script = $this->leerScriptSQL("reinicializarBD-Lavuelta2026.sql");
            $conexion = $this->conectarServidor();

            $conexion->multi_query($script);

            do {
                $resultado = $conexion->store_result();
                if ($resultado) {
                    $resultado->free();
                }
            } while ($conexion->more_results() && $conexion->next_result());

            return "Base de datos reinicializada correctamente.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al reinicializar la base de datos: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al reinicializar la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                try {
                    $conexion->query("SET FOREIGN_KEY_CHECKS = 1");
                } catch (mysqli_sql_exception $e) {
                }
                $conexion->close();
            }
        }
    }
    
    /* Carga la información de las 21 etapas de la carrera desde el archivo en formato CSV (etapas.csv) */
    public function cargarCSV(): string
    {
        $conexion = null;
        $sentencia = null;
        $archivo = null;
        $cargadas = 0;

        try {
            $sql = $this->leerScriptSQL("insertarEtapa.sql");
            $conexion = $this->conectarBaseDatos();
            $sentencia = $conexion->prepare($sql);

            $ruta = __DIR__ . "/etapas.csv";
            if (!file_exists($ruta)) {
                throw new Exception("No se encuentra el archivo '$ruta'.");
            }
            $archivo = fopen($ruta, "r");

            $etapa = 0;
            $fecha = "";
            $salida = "";
            $llegada = "";
            $kilometros = 0.0;
            $sentencia->bind_param("isssd", $etapa, $fecha, $salida, $llegada, $kilometros);

            fgetcsv($archivo, 0, ";", "\"", "\\");

            while (($fila = fgetcsv($archivo, 0, ";", "\"", "\\")) !== false) {
                if (count($fila) < 5) {
                    continue;
                }

                $etapa = (int) $fila[0];
                $fecha = $fila[1];
                $salida = $fila[2];
                $llegada = $fila[3];
                $kilometros = (float) str_replace(" km", "", $fila[4]);

                $sentencia->execute();
                $cargadas++;
            }

            return "Se han cargado $cargadas etapas desde etapas.csv.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar las etapas: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar las etapas: " . $e->getMessage();
        } finally {
            if (is_resource($archivo)) {
                fclose($archivo);
            }
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Carga los equipos y sus corredores desde el archivo en formato JSON (lavuelta.json) */
    public function cargarJSON(): string
    {
        $conexion = null;
        $sentenciaEquipo = null;
        $sentenciaCorredor = null;
        $totalEquipos = 0;
        $totalCorredores = 0;

        try {
            $sqlEquipo = $this->leerScriptSQL("insertarEquipo.sql");
            $sqlCorredor = $this->leerScriptSQL("insertarCorredor.sql");

            $ruta = __DIR__ . "/../js/lavuelta.json";
            if (!file_exists($ruta)) {
                throw new Exception("No se encuentra el archivo '$ruta'.");
            }

            $datos = json_decode(file_get_contents($ruta), true);
            if ($datos === null || !isset($datos["equipos"])) {
                throw new Exception("El archivo lavuelta.json no contiene un JSON válido.");
            }

            $conexion = $this->conectarBaseDatos();
            $sentenciaEquipo = $conexion->prepare($sqlEquipo);
            $sentenciaCorredor = $conexion->prepare($sqlCorredor);

            $idEquipo = 0;
            $codigoUci = "";
            $nombreEquipo = "";
            $sentenciaEquipo->bind_param("iss", $idEquipo, $codigoUci, $nombreEquipo);

            $dorsal = 0;
            $nombreCorredor = "";
            $nacionalidad = "";
            $sentenciaCorredor->bind_param("issi", $dorsal, $nombreCorredor, $nacionalidad, $idEquipo);

            foreach ($datos["equipos"] as $equipo) {
                $idEquipo++;
                $codigoUci = $equipo["codigo_uci"];
                $nombreEquipo = $equipo["nombre"];
                $sentenciaEquipo->execute();
                $totalEquipos++;

                foreach ($equipo["corredores"] as $corredor) {
                    $dorsal = (int) $corredor["dorsal"];
                    $nombreCorredor = $corredor["nombre"] . " " . $corredor["apellidos"];
                    $nacionalidad = $corredor["nacionalidad_codigo"];
                    $sentenciaCorredor->execute();
                    $totalCorredores++;
                }
            }

            return "Se han cargado $totalEquipos equipos y $totalCorredores corredores desde lavuelta.json.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar el JSON: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar el JSON: " . $e->getMessage();
        } finally {
            if ($sentenciaEquipo !== null) {
                $sentenciaEquipo->close();
            }
            if ($sentenciaCorredor !== null) {
                $sentenciaCorredor->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Carga los abandonos de la carrera desde el archivo en formato XML (abandonos.xml) */
    public function cargarXML(): string
    {
        $conexion = null;
        $sentencia = null;
        $cargados = 0;

        try {
            $sql = $this->leerScriptSQL("insertarAbandono.sql");

            $ruta = __DIR__ . "/abandonos.xml";
            if (!file_exists($ruta)) {
                throw new Exception("No se encuentra el archivo '$ruta'.");
            }
            $xml = new SimpleXMLElement(file_get_contents($ruta));

            $conexion = $this->conectarBaseDatos();
            $sentencia = $conexion->prepare($sql);

            $dorsal = 0;
            $etapa = 0;
            $motivo = "";
            $sentencia->bind_param("iis", $dorsal, $etapa, $motivo);

            foreach ($xml->etapa as $elementoEtapa) {
                $etapa = (int) $elementoEtapa["numero"];

                foreach ($elementoEtapa->abandono as $abandono) {
                    $dorsal = (int) $abandono["dorsal"];
                    $motivo = (string) $abandono;

                    $sentencia->execute();
                    $cargados++;
                }
            }

            return "Se han cargado $cargados abandonos desde abandonos.xml.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar los abandonos: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar los abandonos: " . $e->getMessage();
        } finally {
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Obtiene los corredores clasificados en una etapa concreta
    La etapa 21 se lee de etapa21.csv; el resto se descargan con ScraperVuelta */
    private function descargarDatosEtapa(int $numEtapa): array
    {
        if ($numEtapa === 21) {
            $corredores = [];
            $archivo = null;

            try {
                $ruta = __DIR__ . "/etapa21.csv";
                if (!file_exists($ruta)) {
                    throw new Exception("No se encuentra el archivo '$ruta'.");
                }
                $archivo = fopen($ruta, "r");

                fgetcsv($archivo, 0, ";", "\"", "\\");

                while (($fila = fgetcsv($archivo, 0, ";", "\"", "\\")) !== false) {
                    if (count($fila) < 8) {
                        continue;
                    }
                    $corredores[] = new Corredor(
                        $fila[0], $fila[1], $fila[2], $fila[3],
                        $fila[4], $fila[5], $fila[6], $fila[7]
                    );
                }
            } catch (Exception $e) {
                throw new Exception("Error al leer etapa21.csv: " . $e->getMessage());
            } finally {
                if (is_resource($archivo)) {
                    fclose($archivo);
                }
            }

            return $corredores;
        }

        $scraper = new ScraperVuelta($this->urlBaseEtapa . $numEtapa);

        return $scraper->procesar();
    }

    /* Vacía las clasificaciones previas y carga desde la etapa 1 hasta la etapa indicada */
    public function obtenerClasificacionEtapas(int $etapa): string
    {
        $conexion = null;
        $sentencia = null;
        $cargadas = 0;

        try {
            if ($etapa < 1 || $etapa > 21) {
                throw new Exception("El número de etapa debe estar entre 1 y 21.");
            }

            set_time_limit(300);

            $scriptVaciar = $this->leerScriptSQL("vaciarClasificacionEtapa.sql");
            $sqlInsertar = $this->leerScriptSQL("insertarClasificacionEtapa.sql");

            $conexion = $this->conectarBaseDatos();
            $conexion->query($scriptVaciar);

            $sentencia = $conexion->prepare($sqlInsertar);

            $numEtapa = 0;
            $dorsal = 0;
            $posicion = 0;
            $tiempo = 0;
            $bonificacion = 0;
            $penalizacion = 0;
            $sentencia->bind_param(
                "iiiiii",
                $numEtapa, $dorsal, $posicion, $tiempo, $bonificacion, $penalizacion
            );

            for ($n = 1; $n <= $etapa; $n++) {
                $numEtapa = $n;
                $vistos = [];

                foreach ($this->descargarDatosEtapa($n) as $corredor) {
                    $dorsal = (int) $corredor->dorsal;
                    $posicion = (int) $corredor->puesto;

                    if ($dorsal <= 0 || $posicion <= 0 || isset($vistos[$dorsal])) {
                        continue;
                    }
                    $vistos[$dorsal] = true;

                    $tiempo = $this->tiempoEnSegundos($corredor->tiempo);
                    $bonificacion = $this->tiempoEnSegundos($corredor->bonificacion);
                    $penalizacion = $this->tiempoEnSegundos($corredor->penalizacion);

                    $sentencia->execute();
                    $cargadas++;
                }
            }

            return "Se han cargado $cargadas clasificaciones de las etapas 1 a $etapa.";
        } catch (mysqli_sql_exception $e) {
            return "Error MySQL al cargar las clasificaciones: " . $e->getMessage();
        } catch (Exception $e) {
            return "Error general al cargar las clasificaciones: " . $e->getMessage();
        } finally {
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }
    
    /* Abre una única conexión, detecta cuál es la última etapa y devuelve todos los datos de las clasificaciones */
    public function obtenerDatosClasificaciones(): array
    {
        $conexion = null;

        try {
            $conexion = $this->conectarBaseDatos();

            $sql = $this->leerScriptSQL("consultarUltimaEtapa.sql");
            $resultado = $conexion->query($sql);
            $fila = $resultado->fetch_assoc();
            $etapa = (int) $fila["ultima"];

            $datos = [
                'etapaActual' => $etapa,
                'infoEtapa'   => "",
                'etapa'       => [],
                'general'     => [],
                'equipos'     => []
            ];

            if ($etapa === 0) {
                return $datos;
            }

            $datos['infoEtapa'] = $this->obtenerInfoEtapa($conexion, $etapa);
            $datos['etapa'] = $this->obtenerClasificacionEtapaIndividual($conexion, $etapa);
            $datos['general'] = $this->obtenerClasificacionGeneral($conexion, $etapa);
            $datos['equipos'] = $this->obtenerClasificacionEquipos($conexion, $etapa);

            return $datos;
        } catch (mysqli_sql_exception $e) {
            throw new Exception("Error MySQL al obtener las clasificaciones: " . $e->getMessage());
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Devuelve el texto ("Salida > Llegada - dd/mm/aaaa") de una etapa concreta */
    private function obtenerInfoEtapa(mysqli $conexion, int $etapa): string
    {
        $sql = $this->leerScriptSQL("consultarInfoEtapa.sql");

        $sentencia = $conexion->prepare($sql);
        $sentencia->bind_param("i", $etapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $info = "";

        if ($fila = $resultado->fetch_assoc()) {
            $fecha = (new DateTime($fila["fecha"]))->format("d/m/Y");
            $info = $fila["salida"] . " > " . $fila["llegada"] . " - " . $fecha;
        }

        $sentencia->close();

        return $info;
    }

    /* Clasificación individual de una etapa concreta */
    private function obtenerClasificacionEtapaIndividual(mysqli $conexion, int $etapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionEtapa.sql");

        $sentencia = $conexion->prepare($sql);
        $sentencia->bind_param("i", $etapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $clasificacion = [];

        while ($fila = $resultado->fetch_assoc()) {
            $clasificacion[] = $fila;
        }

        $sentencia->close();

        return $clasificacion;
    }

    /* Clasificación general individual acumulada hasta $hastaEtapa */
    private function obtenerClasificacionGeneral(mysqli $conexion, int $hastaEtapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionGeneral.sql");

        $sentencia = $conexion->prepare($sql);
        $sentencia->bind_param("ii", $hastaEtapa, $hastaEtapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $clasificacion = [];
        $posicion = 0;

        while ($fila = $resultado->fetch_assoc()) {
            $posicion++;
            $clasificacion[] = [
                "posicion" => $posicion,
                "dorsal" => $fila["dorsal"],
                "ciclista" => $fila["ciclista"],
                "nacionalidad" => $fila["nacionalidad"],
                "equipo" => $fila["equipo"],
                "tiempo" => $fila["tiempo_total"]
            ];
        }

        $sentencia->close();

        return $clasificacion;
    }

    /* Clasificación general por equipos hasta $hastaEtapa (suma de los 3 mejores tiempos por etapa) */
    private function obtenerClasificacionEquipos(mysqli $conexion, int $hastaEtapa): array
    {
        $sql = $this->leerScriptSQL("consultarClasificacionEquipos.sql");

        $sentencia = $conexion->prepare($sql);
        $sentencia->bind_param("i", $hastaEtapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $equipos = [];
        $contados = [];

        while ($fila = $resultado->fetch_assoc()) {
            $idEquipo = $fila["id_equipo"];
            $clave = $fila["etapa"] . "-" . $idEquipo;

            if (!isset($equipos[$idEquipo])) {
                $equipos[$idEquipo] = [
                    "codigo_uci" => $fila["codigo_uci"],
                    "equipo" => $fila["equipo"],
                    "segundos" => 0
                ];
            }

            if (!isset($contados[$clave])) {
                $contados[$clave] = 0;
            }
            $contados[$clave]++;

            if ($contados[$clave] <= 3) {
                $equipos[$idEquipo]["segundos"] += (int) $fila["tiempo_segundos"];
            }
        }

        $sentencia->close();

        uasort($equipos, function ($a, $b) {
            return $a["segundos"] - $b["segundos"];
        });

        $clasificacion = [];
        $posicion = 0;

        foreach ($equipos as $equipo) {
            $posicion++;
            $total = $equipo["segundos"];

            $clasificacion[] = [
                "posicion" => $posicion,
                "codigo_uci" => $equipo["codigo_uci"],
                "equipo" => $equipo["equipo"],
                "tiempo" => sprintf(
                    "%02d:%02d:%02d",
                    intdiv($total, 3600),
                    intdiv($total % 3600, 60),
                    $total % 60
                )
            ];
        }

        return $clasificacion;
    }


    /* Convierte cadenas de tiempo ("04h 58' 01''", "B : 10''") a segundos enteros */
    private function tiempoEnSegundos(string $tiempo): int
    {
        $limpio = trim(str_replace(['B :', 'P :', '+', 'h', "''", "'"], ' ', $tiempo));

        if ($limpio === '' || $limpio === '-') {
            return 0;
        }

        $partes = array_map('intval', preg_split('/\s+/', $limpio));

        if (count($partes) === 3) {
            return ($partes[0] * 3600) + ($partes[1] * 60) + $partes[2];
        }
        if (count($partes) === 2) {
            return ($partes[0] * 60) + $partes[1];
        }

        return $partes[0] ?? 0;
    }

} // Fin de la clase GestorBaseDatos
