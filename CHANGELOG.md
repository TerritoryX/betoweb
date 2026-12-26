# Changelog

Todos los cambios relevantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) y el proyecto usa [Versionado Semántico](https://semver.org/lang/es/).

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

[0.3.0]: https://github.com/TerritoryX/betoweb/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/TerritoryX/betoweb/releases/tag/v0.2.0
