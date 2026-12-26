# CLAUDE.md

Las reglas de este proyecto están en [`AGENTS.md`](AGENTS.md) y las comunes a todos los repos en `dotfiles/AGENTS.md`. No las repitas aquí.

Específico de Claude Code en este repo:

- Para revisar la interfaz, sirve el sitio con `uv run python -m http.server 8080` y ábrelo en Chrome: `index.html` abierto con `file://` rompe las rutas de `assets/vendor/`.
- No edites `assets/css/main.css` ni `assets/vendor/`: son de la plantilla. Los estilos propios van en el `<style>` de `index.html`.
