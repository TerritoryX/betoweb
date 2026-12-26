# PLAN — betoweb (sitio de la Cocinería Don Beto)

> Estado: **en curso 2026-12-26**. Hecho: pasos 1 a 3, verificados en Chrome con el sitio servido en local. Siguiente paso: el paso 4 (PR) y decidir los pendientes de la sección 5.

## 1. Objetivo

Dejar `TerritoryX/betoweb` como el repo vivo del sitio de la Cocinería Don Beto (Curepto, Maule): sitio estático servido por nginx en contenedor, con los archivos base del estándar y las convenciones de webs aplicadas.

## 2. Decisiones

- **Stack:** sitio estático HTML/CSS/JS sobre la plantilla Yummy de BootstrapMade, servido con nginx en contenedor. No se agrega framework ni build.
- **Versión del código:** se trabaja sobre el `index.html` de este repo. No se porta nada desde `dannlebeau/donbeto.github.io`.
- **Verificación local:** este equipo no tiene Docker, Podman ni WSL, así que la imagen se construye y se prueba en CI (GitHub Actions, Linux). La revisión visual se hace con un servidor estático local (`uv run python -m http.server`).
- **Fuera de alcance:** cambiar textos, fotos, menú, precios o secciones del sitio (testimonios, eventos, reserva de mesa). Eso se decide aparte.

## 3. Pasos

### Paso 1 — Contenedor utilizable

- `Dockerfile`: fijar la imagen base de nginx por versión y sacar la instalación de vim.
- `docker-compose.yml`: quitar el volumen `./app:/app` (carpeta que no existe), quitar `version:` (obsoleto) y publicar en `8080:80`.
- **Cómo lo demuestro:** job de CI que hace `docker compose up --build -d` y un `curl` al sitio → responde 200 y el HTML trae "Don Beto".

### Paso 2 — Archivos base del repo

- `README.md` (Standard Readme en español), `CHANGELOG.md`, `.gitignore`, `AGENTS.md`, `CLAUDE.md` y `.github/` (changelog, seguridad, etiqueta, Dependabot) desde `dotfiles/templates/`.
- **Cómo lo demuestro:** los checks del PR pasan en verde (changelog, zizmor, gitleaks) y el README no tiene enlaces rotos.

### Paso 3 — Convenciones de webs

- Selector de tema Sistema / Claro / Oscuro (`localStorage` + `<html data-theme>`, script en `<head>` antes de pintar) y bloqueo del menú contextual salvo en enlaces y campos de texto.
- **Cómo lo demuestro:** servir el sitio en local, abrirlo en Chrome, rotar los tres temas, recargar y ver que persiste; clic derecho bloqueado fuera de los campos de texto.

### Paso 4 — Cierre

- `CHANGELOG.md` con versión y fecha, commit por paso, push y PR con `gh pr create --repo TerritoryX/betoweb`.
- **Cómo lo demuestro:** PR abierto con la verificación de cada paso en la descripción. El merge lo hace un humano.

## 4. Estado

- [x] Paso 1 — Contenedor utilizable (la build se comprueba en CI, no en este equipo)
- [x] Paso 2 — Archivos base del repo
- [x] Paso 3 — Convenciones de webs
- [ ] Paso 4 — Cierre

## 5. Notas / fallos

- 2026-12-26: no hay Docker, Podman ni WSL en este equipo (`wsl.exe` existe pero el subsistema no está instalado). Siguiendo las reglas, no se instala nada: la prueba del contenedor queda en CI.
- Pendientes de decisión del usuario, fuera de esta rama: qué hacer con las secciones de plantilla (testimonios y eventos con contenido de relleno), con el formulario de reserva y contacto en PHP (nginx sin php-fpm no los ejecuta) y con `sample-inner-page.html`.
- 2026-12-26: hallazgos que quedan abiertos, en orden de importancia:
  1. **Clave de API de Google Maps a la vista** en `index.html` (repo público desde 2023). Está restringida por sitio: desde `localhost` el mapa responde "This IP, site or mobile application is not authorized to use this API key". Hay que revisar las restricciones en la consola de Google Cloud y rotarla si corresponde; el check de gitleaks la marcará en el PR.
  2. **No hay menú en móvil:** el botón `mobile-nav-toggle` está comentado en el header, así que bajo 1280 px la navegación queda fuera de pantalla.
  3. **Formularios en PHP** (`forms/contact.php`, `forms/book-a-table.php`): nginx no ejecuta PHP, así que el formulario de contacto y el de reserva no envían nada.
  4. **Contenido de relleno de la plantilla:** testimonios y eventos con texto en latín, "Starters/Dinner" en el menú, precios en dólares, `sample-inner-page.html` y el botón del formulario rotulado "Mensaje Enviado".
