# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) y el proyecto usa [Versionado Semántico](https://semver.org/lang/es/).

## [0.5.0] - 2026-12-26

### Added

- Sección "Dónde queda" con un mapa de la comuna de Curepto dibujado a partir de datos de OpenStreetMap: contorno comunal, costa del Pacífico, río Mataquito, esteros y quebradas, cerros de la cordillera de la costa, localidades rurales y el punto de la cocinería, más un recuadro que ubica la comuna dentro de la Región del Maule. Responde a la pregunta que más se repite, "¿dónde queda Curepto?", sin depender de un mapa de terceros ni de una clave de API.
- `herramientas/genera-mapa-curepto.py`: el generador del mapa, que baja los datos de Overpass y escribe el SVG. El mapa no se edita a mano.
- Entrada "Dónde queda" en el menú de navegación.
- Enlace de "Cómo llegar", que abre la ruta hacia Lisandro Gajardo 35 en Google Maps.
- El crédito del pie vuelve a ser un enlace, ahora a una dirección que existe.

### Changed

- "Menu" pasa a "Menú" en el menú de navegación.
- La atribución de OpenStreetMap va bajo el mapa, en el HTML, y no dentro del dibujo: dentro del SVG se ocultaba en pantallas chicas, y la licencia ODbL pide que esté visible.

### Fixed

- El dominio `donbeto.cl` venció y lo registró otra empresa, así que el sitio no puede apuntar ahí. El dominio documentado sigue siendo `cocineriadonbeto.cl`.

## [0.4.0] - 2026-12-26

### Added

- SEO local para búsquedas como "restaurante en Curepto" o "comida casera en Curepto": título y descripción propios, `canonical`, etiquetas Open Graph y Twitter para cuando se comparte el enlace, y metadatos de lugar (`geo.region`, `geo.position`).
- Datos estructurados `schema.org/Restaurant` con nombre, dirección, coordenadas, teléfono, correo, horario, tipo de cocina y año de fundación, que es lo que Google lee para mostrar el negocio con su ficha.
- `robots.txt` y `sitemap.xml`.
- Pedido por WhatsApp: botón en el titular, botón flotante siempre visible, llamada a la acción al final del menú y accesos en contacto y en el pie.
- Teléfono y correo clickeables (`tel:` y `mailto:`), y la dirección enlazada a Google Maps.
- El formulario de contacto arma el mensaje con lo que se escribió y lo abre en WhatsApp, listo para enviar.

### Changed

- El único `<h1>` pasa del logo al titular, que ahora dice "Comida casera en Curepto": antes la página no declaraba en su encabezado principal qué es ni dónde está.
- La foto principal y la vista previa al compartir usan una foto real del local en vez de la imagen de stock de la plantilla.
- El menú muestra tres preparaciones reales fotografiadas en la cocinería, en vez de los 24 platos de relleno de la plantilla, que estaban en latín y con precios en dólares.
- La galería usa siete fotos distintas, todas con texto alternativo descriptivo: antes repetía dos veces la misma imagen.
- El fondo de las cifras es una foto de la cocina a leña, en vez de la foto de stock de waffles que traía la plantilla.
- La señora Mila se ilustra con una foto de sus sopaipillas, no con la foto de stock de otra persona que traía la plantilla.
- Encabezado de la sección de historia: "Información" pasa a "Nuestra historia", y el de cocineros a "Quiénes cocinan".
- El mapa usa el embed público de Google Maps, sin clave de API: así no hay un secreto en el repositorio ni el mapa se rompe si la clave cambia.

### Fixed

- El formulario de contacto enviaba a `forms/contact.php`, que nginx no ejecuta: el mensaje no llegaba a ninguna parte y el botón decía "Mensaje Enviado" antes de enviar nada.
- El contador decía "365 días abiertos", que contradecía el propio horario (domingo cerrado); ahora muestra los años cocinando desde 1990.
- Faltas de ortografía en la sección de historia ("Mi principios", "se tendra comida fresca y del dia") y en la de cocineros ("esta encargado").
- Enlaces que no llevaban a ninguna parte: los de Instagram y LinkedIn del pie (apuntaban a `#`) y el del autor (apuntaba a una cadena vacía, lo que recargaba la página).
- Los logos de medios de pago usaban rutas absolutas, que se rompen si el sitio no cuelga de la raíz del dominio.
- Un `id` duplicado (`stats-counter`) en una sección vacía, que hacía el HTML inválido.

### Removed

- Secciones de relleno de la plantilla que se publicaban tal cual: testimonios atribuidos a personas inventadas, eventos descritos en latín y el formulario de reservas, que nginx no puede ejecutar porque es PHP.
- `forms/`: los dos scripts PHP de la plantilla, que ya no usa nada.
- `sample-inner-page.html`: página de ejemplo de la plantilla, en inglés y en latín, que no estaba enlazada desde ninguna parte pero un buscador podía indexar.

### Security

- La clave de API de Google Maps sale del HTML junto con el iframe que la usaba. Sigue presente en el historial del repositorio, que es público, así que hay que revocarla y rotarla en Google Cloud: quitarla del código no basta.

## [0.3.0] - 2026-12-26

### Fixed

- La build de la imagen, que fallaba porque `.dockerignore` dejaba fuera `nginx.conf` y el `Dockerfile` lo copiaba: ahora la configuración viaja con el sitio y se mueve a `conf.d` dentro de la imagen.

### Changed

- La historia de la sección "Acerca de nosotros": el incendio que destruyó la casa hace tres años, que la cocinería nunca dejó de funcionar y que hoy se levantan los nuevos cimientos. De paso se corrigió la ortografía del texto y se quitó el marcador "el bombero XXX", que había quedado sin completar.

## [0.2.0] - 2026-12-26

### Added

- Selector de tema Sistema / Claro / Oscuro, guardado en `localStorage` y aplicado en `<html data-theme>`.
- Bloqueo del menú contextual fuera de enlaces y campos de texto.
- Archivos base del repo: `README.md`, `CHANGELOG.md`, `PLAN.md`, `AGENTS.md`, `CLAUDE.md` y `.gitignore`.
- `.github/`: checks de changelog, seguridad (zizmor y gitleaks), etiqueta y Dependabot para las Actions.
- Job de CI que construye la imagen y comprueba que nginx sirve el sitio y sus assets.
- `.dockerignore`, para que la imagen no incluya el repositorio ni la documentación.

### Changed

- `Dockerfile`: imagen base fijada en `nginx:1.27-alpine`.
- `docker-compose.yml`: el sitio se publica en el puerto 8080 y la imagen local se llama `betoweb:local`.

### Fixed

- El idioma del documento, que decía `lang="en"` en una página en español.
- La entidad rota `&copy 2024;` del pie, que ahora muestra el año en curso.
- Los iframes del video de Facebook y del mapa, con ancho fijo de 560 y 1300 píxeles, que desbordaban la página en pantallas angostas.

### Removed

- Instalación de vim en la imagen, que no corresponde a una imagen de producción.
- Volumen `./app:/app` del compose, que apuntaba a una carpeta inexistente, y la clave `version:`, obsoleta en Compose v2.

### Security

- `nginx.conf`: `autoindex off`, para no exponer el listado de directorios.

[0.5.0]: https://github.com/TerritoryX/betoweb/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/TerritoryX/betoweb/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/TerritoryX/betoweb/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/TerritoryX/betoweb/releases/tag/v0.2.0
