<?php
declare(strict_types=1);
require_once 'php/controladorClasificaciones.php';
$controlador = new ControladorClasificaciones();
$contenidoMain = $controlador->obtenerContenidoMain();
?>
<!DOCTYPE HTML>

<html lang="es">
<head>
    <!-- Datos que describen el documento -->
    <meta charset="UTF-8" />
    <title>LaVuelta2026: Clasificaciones</title>
     <link rel="icon" href="multimedia/favicon.ico" type="image/x-icon" />
<meta name="author" content="Joaquín Alfaro López" />
    <meta name="description" content="Documento clasificaciones.php del proyecto LaVuelta2026" />

    <meta name ="viewport" content ="width=device-width, initial-scale=1.0" />

    <!--Enlace a las hojas de estilo-->
    <link rel="stylesheet" type="text/css" href="estilo/estilo.css" />
    <link rel="stylesheet" type="text/css" href="estilo/layout.css" />
    <script src="js/menu.js" defer></script>
    <script src="js/buscador.js" defer></script>
</head>

<body>
   <!-- contenido de clasificaciones.php  -->
    <header>
        <h1><a href="index.html">LaVuelta2026</a></h1>
        <button type="button" aria-label="Abrir menú de navegación" aria-expanded="false">☰</button>
        <nav>
        <a href="index.html" title="Página de inicio con noticias de La Vuelta 2026">Inicio</a>
        <a href="ciclista.html" title="Información sobre el ciclista César Macías Estrada">Ciclista</a>
        <a href="equipo.html" title="Información sobre el equipo Burgos-Burpellet-BH">Equipo</a>
        <a href="etapa.html" title="Información de la etapa Almuñécar-Loja">Etapa</a>
        <a href="meteorologia.html" title="Tiempo meteorológico en el lugar de salida de la etapa">Meteorología</a>
        <a href="clasificaciones.php" aria-current="page" title="Clasificaciones de la carrera">Clasificaciones</a>
        <a href="juegos.html" title="Juego de preguntas sobre la etapa">Juegos</a>
        <a href="ayuda.html" title="Ayuda sobre el uso de la aplicación">Ayuda</a>
        </nav>
    </header> 

        <!-- Herramientas -->
    <div>
    <search aria-label="Buscador">
    <label for="busqueda"><img src="multimedia/buscador.png" width="16" height="16" alt="icono lupa" /></label>
    <input type="search" id="busqueda" aria-label="Buscar" placeholder="Buscar…" />
    </search>
    <a href="php/admin.php" title="Acceso a la administración de LaVuelta2026">
    <img src="multimedia/admin.png" alt="icono admin" width="16" height="16" /> Admin</a>
    </div>

    <nav aria-label="migas">
    <ol>
        <li><a href="index.html">Inicio</a></li>
        <li>|</li>
        <li>Clasificaciones</li>
    </ol>
    </nav>

    <main>
        <?= $contenidoMain ?>
    </main>
    <footer>
        <p>Joaquín Alfaro López</p>
        <address>
            <a href="mailto:UO289959@uniovi.es">UO289959@uniovi.es
            </a>
        </address>
    </footer>
</body>
</html>