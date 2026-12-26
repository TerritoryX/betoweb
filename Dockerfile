# Sitio estático servido por nginx. Imagen fijada por versión para que la build sea reproducible.
FROM nginx:1.27-alpine

# Archivos del sitio (lo que no se sirve queda excluido en .dockerignore)
COPY . /usr/share/nginx/html

# La configuración viaja con el sitio: se mueve a su lugar para no servirla como archivo.
RUN mv /usr/share/nginx/html/nginx.conf /etc/nginx/conf.d/default.conf

# La imagen base ya arranca nginx en primer plano con este mismo comando.
CMD ["nginx", "-g", "daemon off;"]
