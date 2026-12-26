# Cocinería Don Beto _(betoweb)_

Sitio web de la Cocinería Don Beto, comida casera de Curepto, Maule.

Sitio estático de una página (menú, galería, equipo y contacto) construido sobre la plantilla [Yummy](https://bootstrapmade.com/yummy-bootstrap-restaurant-website-template/) de BootstrapMade y servido con nginx en contenedor. El plan y el estado de cada paso están en [`PLAN.md`](PLAN.md); los cambios, en [`CHANGELOG.md`](CHANGELOG.md).

## Instalación

### Dependencias

- Docker o Podman con `compose` (para levantarlo como en producción).
- [`uv`](https://docs.astral.sh/uv/) (opcional, solo para servirlo sin contenedor).

```sh
git clone https://github.com/TerritoryX/betoweb.git
cd betoweb
```

No hay dependencias que instalar: las librerías del front (Bootstrap, AOS, GLightbox, Swiper, PureCounter) están versionadas en `assets/vendor/`.

## Uso

```sh
# Como en producción: nginx en contenedor
docker compose up --build

# Sin contenedor, solo para revisar la interfaz
uv run python -m http.server 8080
```

En ambos casos el sitio queda en <http://localhost:8080>.

## Estructura

| Carpeta | Qué hay |
|---|---|
| `assets/css/`, `assets/scss/` | Estilos de la plantilla (`main.css`) |
| `assets/js/` | `main.js`: navegación, scroll, carruseles y contadores |
| `assets/img/` | Fotos del local, platos, equipo y logos de medios de pago |
| `assets/vendor/` | Librerías del front, versionadas |
| `robots.txt`, `sitemap.xml` | Qué puede indexar un buscador y dónde está la página |
| `herramientas/` | El generador del mapa de la comuna; no se despliega |

## Pruebas

No hay suite de pruebas: es un sitio estático. Cada PR corre en GitHub Actions:

```sh
# Lo mismo que hace el job "contenedor" de CI
docker compose up --build --detach
curl --fail --silent http://localhost:8080/ | grep "Don Beto"
docker compose down
```

Además corren los checks de changelog (`.github/workflows/changelog.yaml`) y de seguridad con zizmor y gitleaks (`.github/workflows/security.yaml`).

## Datos y configuración

- El contenido (menú, textos, fotos) está escrito directamente en `index.html` y en `assets/img/`: no hay base de datos ni CMS.
- El sitio no necesita variables de entorno.
- **Dominio:** `cocineriadonbeto.cl`. Si cambia, hay que corregirlo en los tres lugares a la vez: el `<head>` de `index.html` (`canonical`, Open Graph, Twitter y el bloque JSON-LD), `robots.txt` y `sitemap.xml`. El dominio antiguo, `donbeto.cl`, venció y lo tiene otra empresa desde entonces.
- **El mapa de la sección "Dónde queda" no se edita a mano.** Lo dibuja `herramientas/genera-mapa-curepto.py` con datos de OpenStreetMap y el SVG se pega en `index.html`:

  ```sh
  uv run python herramientas/genera-mapa-curepto.py mapa.svg --cache .cache-overpass
  ```

  Los datos son ODbL: la atribución bajo el mapa no se saca.
- **Datos de contacto:** la dirección, el teléfono, el correo y el horario están en la sección de contacto, en el pie y en el JSON-LD del `<head>`. Deben decir exactamente lo mismo en los tres sitios y en la ficha de Google: si no calzan, Google desconfía de todos.

## Contribuir

Los cambios se proponen con una rama y un PR, que revisa y mezcla un humano. Las dudas van en los issues del repo.

## Licencia

`UNLICENSED` © TerritoryX. La plantilla Yummy se usa bajo la [licencia de BootstrapMade](https://bootstrapmade.com/license/).
