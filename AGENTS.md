# AGENTS.md

Guía para agentes que trabajen en este repositorio. Todo el proyecto (código, comentarios, docs y UI) está en **español**.

## Reglas comunes

Las reglas que valen para todos los repos viven en el repo **`dotfiles`** (`C:\Users\cfcyp\Desktop\proyectos\dotfiles\AGENTS.md`). Este archivo solo agrega lo específico del proyecto; si algo choca, manda el de este repo.

## Qué es

Sitio web de la Cocinería Don Beto (Curepto, Maule): una sola página estática servida por nginx en contenedor. La regla que no se rompe: **sin build y sin framework**. El sitio se edita en `index.html` y se sirve tal cual; las librerías del front van versionadas en `assets/vendor/`, no por CDN ni por gestor de paquetes.

## Estructura

| Carpeta | Contenido |
|---|---|
| `assets/css/`, `assets/scss/` | Estilos de la plantilla Yummy (`main.css`) |
| `assets/js/` | `main.js`: navegación, scroll, carruseles y contadores |
| `assets/img/` | Fotos y logos |
| `assets/vendor/` | Bootstrap, AOS, GLightbox, Swiper y PureCounter, versionados |
| `forms/` | Formularios PHP heredados de la plantilla, que nginx no ejecuta |

## Comandos

```sh
docker compose up --build        # como en producción, en http://localhost:8080
uv run python -m http.server 8080  # solo para revisar la interfaz
```

## Convenciones de código

- HTML, CSS y JS a mano, con la estructura y las clases de la plantilla Yummy. Los ajustes de color y de tema van en el bloque `<style>` de `index.html`, no editando `main.css` de la plantilla.
- Los textos del sitio van en español de Chile y con comillas rectas.
- No introducir frameworks, bundlers, TypeScript ni linters sin pedirlo.

## Datos sensibles a cambios

- El contenido (menú, textos, horarios, fotos) está escrito en `index.html` y en `assets/img/`: no hay base de datos. Un cambio de contenido se registra igual en `CHANGELOG.md`.
- `nginx.conf`, `Dockerfile` y `docker-compose.yml` definen cómo se sirve el sitio: al tocarlos, comprobar que el job `contenedor` de CI sigue pasando.

## Flujo de trabajo

- Lo común (rama antes de tocar, commits, push, PR, CHANGELOG y versión) está en `dotfiles/AGENTS.md`; no se repite aquí.
- Este equipo no tiene Docker, Podman ni WSL: la prueba del contenedor corre en CI (`.github/workflows/ci.yaml`), no en local.
- No se porta código desde `dannlebeau/donbeto.github.io`, que es otra versión del mismo sitio y quedó como histórico.
