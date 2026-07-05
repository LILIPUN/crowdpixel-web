FROM nginx:1.27-alpine

# Quitar el contenido por defecto de nginx
RUN rm -rf /usr/share/nginx/html/*

# Copiar la web estática
COPY index.html /usr/share/nginx/html/
COPY assets /usr/share/nginx/html/assets

# Configuración de nginx (gzip, cache de assets, soporte de vídeo por rangos)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || exit 1

CMD ["nginx", "-g", "daemon off;"]
