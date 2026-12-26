# PLAN — betoweb (sitio de la Cocinería Don Beto)

> Estado: **en curso 2026-12-26**. Hecho: pasos 1 a 6. Siguiente: lo de la sección 6, que necesita decisiones o datos del dueño del negocio.

## 1. Objetivo

Que la Cocinería Don Beto (Lisandro Gajardo 35, Curepto, Maule) aparezca primero cuando alguien busca "restaurante en Curepto", "comida casera en Curepto" o "cocinería Curepto", y que quien llegue al sitio pueda pedir sin fricción.

Conviene tener claro cómo se gana esa búsqueda, porque no todo depende de la web:

1. **La ficha de Google Business Profile** decide el bloque del mapa, que es lo que sale más arriba en una búsqueda local. Sin ficha no se compite por ese espacio, por buena que sea la web.
2. **Las reseñas** de clientes reales en esa ficha ordenan quién va primero dentro del mapa.
3. **La web** sostiene los resultados de abajo y le confirma a Google los datos del negocio. Es lo único que se hace desde este repo.

## 2. Decisiones

- **Stack:** sitio estático HTML/CSS/JS sobre la plantilla Yummy de BootstrapMade, servido con nginx en contenedor. No se agrega framework ni build.
- **Versión del código:** se trabaja sobre el `index.html` de este repo. No se porta nada desde `dannlebeau/donbeto.github.io`.
- **Verificación local:** este equipo no tiene Docker, Podman ni WSL, así que la imagen se construye y se prueba en CI (GitHub Actions, Linux). La revisión visual se hace con un servidor estático local (`uv run python -m http.server`).
- **Dominio:** `cocineriadonbeto.cl`. Aparece en tres lugares que hay que cambiar juntos: el `<head>` de `index.html` (canonical, Open Graph, Twitter y el JSON-LD), `robots.txt` y `sitemap.xml`.
  - El dominio antiguo, `donbeto.cl`, venció y lo registró otra empresa: el 2026-12-26 resolvía a 138.255.103.114 y servía el sitio de "Don Beto | Exportadora e Importadora". Mientras lo mantengan, no se recupera. Si algún día vuelve a quedar libre, el dueño del negocio lo comprará y lo apuntará a este mismo sitio.
- **El mapa de la comuna no se edita a mano.** Lo dibuja `herramientas/genera-mapa-curepto.py` con datos de OpenStreetMap, y el SVG resultante se pega dentro del `<figure>` de la sección `#donde`. Los datos son ODbL, así que la atribución bajo el mapa no se saca.
- **Nada inventado:** no se escriben platos, precios ni reseñas que no consten. El relleno de la plantilla se saca; lo que lo reemplaza sale de las fotos del propio local o de datos que ya estaban en el sitio.

## 3. Pasos hechos

### Paso 1 — Contenedor utilizable

- `Dockerfile` con la imagen base fijada, `docker-compose.yml` publicando en `8080:80`.
- **Demostrado:** job de CI que hace `docker compose up --build -d` y un `curl` → 200 y el HTML trae "Don Beto".

### Paso 2 — Archivos base del repo

- `README.md`, `CHANGELOG.md`, `.gitignore`, `AGENTS.md`, `CLAUDE.md` y `.github/` desde `dotfiles/templates/`.
- **Demostrado:** los checks del PR en verde.

### Paso 3 — Convenciones de webs

- Selector de tema Sistema / Claro / Oscuro y bloqueo del menú contextual.
- **Demostrado:** por CDP, el ciclo `system → light → dark → system` con `localStorage` y `aria-label` correctos, y el clic derecho bloqueado fuera de enlaces y campos.

### Paso 4 — La historia del incendio

- **Demostrado:** la sección "Acerca de nosotros" capturada en Chrome.

### Paso 5 — SEO local y conversión

- `<head>` con título, descripción, `canonical`, Open Graph, Twitter y metadatos de lugar.
- Datos estructurados `schema.org/Restaurant` con dirección, coordenadas, horario y teléfono.
- `robots.txt` y `sitemap.xml`.
- Un solo `<h1>`, en el titular y con la palabra clave ("Comida casera en Curepto").
- Pedido por WhatsApp en el titular, flotante, al cierre del menú, en contacto y en el pie.
- Fuera el relleno de la plantilla: menú en latín con precios en dólares, testimonios inventados, eventos en inglés, los scripts PHP que nginx no ejecuta y `sample-inner-page.html`.
- El formulario de contacto arma el mensaje y lo abre en WhatsApp, en vez de enviarlo a un PHP que no corre.
- **Demostrado:** por CDP sobre el sitio servido en local — un solo `h1`, sin `id` duplicados, 0 imágenes sin `alt`, 0 iframes sin `title`, 5 enlaces a WhatsApp, 0 rastros de texto de plantilla, JSON-LD que parsea como `Restaurant`, el botón flotante sin solaparse con el de volver arriba, el formulario armando bien la URL de WhatsApp sin recargar la página, y 0 desbordes horizontales a 1280, 768 y 390 px. Capturas en tema claro y oscuro de toda la página.

### Paso 6 — Mapa de la comuna

- Sección "Dónde queda" con el contorno de Curepto, la costa, el río Mataquito, sus esteros y quebradas, los cerros de la cordillera de la costa, las localidades rurales y el punto de la cocinería, más un recuadro que la ubica en la Región del Maule.
- El dibujo sale de `herramientas/genera-mapa-curepto.py`; el SVG no lleva colores propios, los toma de las variables del tema.

```sh
uv run python herramientas/genera-mapa-curepto.py mapa.svg --cache .cache-overpass
```

- **Demostrado:** por CDP sobre el sitio servido en local — un solo `h1`, sin `id` duplicados, 0 desbordes horizontales a 1280 y 390 px, el SVG con `role="img"`, `<title>` y `<desc>`, el enlace nuevo en el menú y el crédito del pie apuntando a una URL real. Capturas de la sección en claro, en oscuro y en móvil. El SVG que está en `index.html` se regeneró con el script y salió byte por byte igual.

## 4. Cómo verificar

```sh
uv run python -m http.server 8080   # y abrir http://localhost:8080
```

Abrir el sitio con `file://` no sirve: se rompen las rutas de `assets/vendor/`.

## 5. Estado

- [x] Paso 1 — Contenedor utilizable
- [x] Paso 2 — Archivos base del repo
- [x] Paso 3 — Convenciones de webs
- [x] Paso 4 — La historia del incendio
- [x] Paso 5 — SEO local y conversión
- [x] Paso 6 — Mapa de la comuna

## 6. Lo que falta, en orden de impacto en las ventas

1. **Crear la ficha de Google Business Profile** (en `business.google.com`), con la categoría "Cocinería" o "Restaurante de comida casera", la dirección exacta, el horario, el teléfono y fotos reales. Google envía una postal con un código al local para verificarla; hasta que se verifique, la ficha no aparece. **Es el paso que más mueve la aguja y no se puede hacer desde este repo.**
2. **Pedir reseñas a los clientes de siempre.** Dentro del mapa, el orden lo deciden en buena parte la cantidad y la frescura de las reseñas. No se inventan ni se compran: se le pide a quien ya viene.
3. **Comprar `cocineriadonbeto.cl`** (NIC Chile, ~$10.000 al año) y publicar el sitio ahí. Hoy este repo no tiene GitHub Pages activo, así que el sitio no está publicado en ninguna parte: lo único en línea es la versión vieja en `dannlebeau.github.io/donbeto.github.io/`. El dominio ya está escrito en los tres lugares de la sección 2, así que al comprarlo no hay que tocar nada.
4. **Pasar el menú real con precios en pesos.** Hoy el menú muestra tres preparaciones reales sin precio, porque no consta cuáles son los platos ni cuánto valen. Con la lista se arma el menú completo y se agrega `hasMenu` detallado al JSON-LD, que es lo que permite que Google muestre los platos.
5. **Revocar y rotar la clave de API de Google Maps.** Ya no está en el HTML, pero sigue en el historial del repositorio, que es público. Borrarla del código no basta.
6. **Menú de navegación en móvil:** el botón `mobile-nav-toggle` está comentado en el header, así que bajo 1280 px no hay navegación. La mayoría de las visitas de un restaurante llegan desde el teléfono.
7. **Más fotos en la galería:** hay 18 fotos en `assets/img/cocineria/` y solo se usan 7.
8. **Enlaces a las redes reales** (Facebook, Instagram): hoy no hay ninguno. Cuando existan, van en el pie y en `sameAs` del JSON-LD, que es como Google confirma que es el mismo negocio.


## 7. Notas

- 2026-12-26: no hay Docker, Podman ni WSL en este equipo. Siguiendo las reglas, no se instala nada: la prueba del contenedor queda en CI.
- 2026-12-26: las coordenadas del JSON-LD (`-35.0980, -72.0187`) son del tramo de la calle Lisandro Gajardo según OpenStreetMap, no del número 35. Conviene afinarlas con las de la ficha de Google cuando exista.
- 2026-12-26: `assets/img/cocineria/foto_18.jpeg` es idéntica a `foto_16.jpeg`.
- 2026-12-26: la comuna de Curepto es la relación 252836 de OpenStreetMap (`dpachile:id` 07103). Las distancias que muestra la sección "Dónde queda" son en línea recta, calculadas desde las coordenadas del pueblo; por carretera son mayores.
