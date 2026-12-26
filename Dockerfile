# Sitio estático servido por nginx. Imagen fijada por versión para que la build sea reproducible.
FROM nginx:1.27-alpine

# Configuración del servidor
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Archivos del sitio (lo que no se sirve queda excluido en .dockerignore)
COPY . /usr/share/nginx/html

# La imagen base ya arranca nginx en primer plano con este mismo comando.
CMD ["nginx", "-g", "daemon off;"]
