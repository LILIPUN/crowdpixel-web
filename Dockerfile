FROM nginx:1.27-alpine

# Quitar el contenido por defecto de nginx
RUN rm -rf /usr/share/nginx/html/* && apk add --no-cache python3 ca-certificates
COPY server /app/server
RUN mkdir -p /var/lib/crowdpixel-lite && chmod 700 /var/lib/crowdpixel-lite

# Copiar la web estática
COPY discovery/ /usr/share/nginx/html/
COPY index.html /usr/share/nginx/html/
COPY assets /usr/share/nginx/html/assets
COPY lite /usr/share/nginx/html/lite
COPY alternativa-pulseras-led /usr/share/nginx/html/alternativa-pulseras-led
COPY luces-moviles-conciertos /usr/share/nginx/html/luces-moviles-conciertos
COPY activaciones-marca-eventos /usr/share/nginx/html/activaciones-marca-eventos
COPY tu-logo-en-la-grada /usr/share/nginx/html/tu-logo-en-la-grada
COPY video /usr/share/nginx/html/video
COPY en /usr/share/nginx/html/en

# Configuración de nginx (gzip, cache de assets, soporte de vídeo por rangos)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || exit 1

CMD ["sh", "/app/server/start.sh"]
