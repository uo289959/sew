<?php
//Declarar el uso estricto de tipos
declare(strict_types=1);
//Cargar controladorClasificaciones.php
require_once 'controladorAdmin.php';
//Crear instancia de la clase ControladorClasificaciones
$controlador = new ControladorAdmin();
//Invocar al metodo para obtener el contenido completo que se incorpora a <main> de Clasificaciones
$contenidoMain = $controlador->obtenerContenidoMain();
?>

<!DOCTYPE HTML>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>LaVuelta2026: Administración</title>

    <meta name="author" content="Joaquín Alfaro López">
    <meta name="description" content="Documento admin.php del proyecto La Vuelta 2026">
    
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <link rel="icon" href="../multimedia/favicon.ico">
    <link rel="stylesheet" type="text/css" href="../estilo/estilo.css">
    <link rel="stylesheet" type="text/css" href="../estilo/layout.css">

    <script src="../js/buscador.js" defer></script>
    <script src="../js/menu.js" defer></script>
</head>

<body>

<header>
    <h1><a href="../index.html">LaVuelta2026</a></h1>
    <button type="button" aria-label="Abrir menú de navegación" aria-expanded="false">☰</button>
    <nav>
        <a href="../index.html">Inicio</a>
        <a href="../ciclista.html">Ciclista</a>
        <a href="../equipo.html">Equipo</a>
        <a href="../etapa.html">Etapa</a>
        <a href="../meteorologia.html">Meteorologia</a>
        <a href="../clasificaciones.php">Clasificaciones</a>
        <a href="../juegos.html">Juegos</a>
        <a href="../ayuda.html">Ayuda</a>
    </nav>
</header>

<!-- Herramientas -->
<div>
    <search aria-label="Buscador">
    <label for="busqueda"><img src="../multimedia/buscador.png" width="16" height="16" alt="icono lupa" /></label>
    <input type="search" id="busqueda" aria-label="Buscar" placeholder="Buscar…" />
    </search>
    <a href="admin.php" title="Acceso a la administración de LaVuelta2026" aria-current="page"><img src="../multimedia/admin.png" alt="icono admin" width="16" height="16" /> Admin</a>
</div>

<nav aria-label="migas">
    <ol>
        <li><a href="../index.html">Inicio</a></li>
        <li>|</li>
        <li>Admin</li>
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
