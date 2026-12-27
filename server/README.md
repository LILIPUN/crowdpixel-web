# CrowdPixel Lite: formularios y correo

La landing se integra en `/lite/`. La home conserva su contenido y añade el enlace Lite al menú.

## Envío

`POST /api/lite/leads` valida el formulario y guarda la solicitud y sus mensajes en SQLite. El trabajador envía por SMTP con TLS y reintenta los errores. Una respuesta 202 confirma la recepción de la solicitud, no la llegada a la bandeja del cliente. El identificador de solicitud evita duplicados al reintentar desde la web.

El correo del cliente es HTML con alternativa de texto y personalización por nombre y plan. El aviso interno permite responder directamente al solicitante. `info@dalstonlabs.es` es un alias de `leila@dalstonlabs.es`: se configura un único aviso al buzón real para evitar duplicados.

## Configuración privada en producción

Configurar las variables de `server/.env.example` en el servicio de Easypanel. Nunca subir contraseñas al repositorio. Remitente público: info@dalstonlabs.es con nombre CrowdPixel; las respuestas van al mismo alias, que entrega en el buzón de Leila. El envío automático usa Resend con el dominio autenticado y una clave limitada a enviar desde ese dominio. Hostinger mantiene la recepción. `RESEND_DOMAIN_VERIFIED=1` se activa únicamente después de verificar los registros DNS; antes, el formulario no acepta solicitudes para envío. La contraseña del buzón de Leila no es necesaria en el servicio web con este transporte.

Montar un directorio persistente del servidor en `/var/lib/crowdpixel-lite`. El archivo privado `pricing.json` en ese directorio contiene las claves SALA, CLUB y STAGE y su texto de tarifa aprobado. Este archivo no se sirve por HTTP ni se incluye en GitHub. SQLite conserva las solicitudes y estados de correo hasta 30 días.

Antes de publicar: configurar SMTP, comprobar TLS/autenticación y envío como alias, enviar una solicitud de prueba a la cuenta interna, comprobar correo al cliente y aviso, y verificar `/lite/`, home y vídeo tras desplegar.

## Desarrollo

- Generar Lite ES/EN: `python3 tools/build-lite.py`
- Generar la home inglesa: `python3 tools/build-home.py`
- Español: `/` y `/lite/`. Inglés: `/en/` y `/lite/en/`. Las traducciones editoriales están en `tools/home-en.json` y `tools/lite-en.json`; el generador rechaza textos nuevos sin traducir.
- Las solicitudes guardan el idioma elegido (`es` o `en`) para enviar el correo correspondiente.
- Verificar backend y plantillas: `python3 -m unittest discover -s tests -v`
- Verificar JS: `node --check lite/app.js`
- Generar vistas de correo locales: `LITE_PRICING_FILE=/ruta/privada/pricing.json python3 server/emails.py`
- La imagen Docker ejecuta nginx y el servicio de correo. El endpoint de correo solo escucha en localhost dentro del contenedor.

La DEMO registra una solicitud de acceso. La landing y sus emails no crean cuentas, eventos ni una consola Lite: esas funciones requieren el desarrollo del producto.
