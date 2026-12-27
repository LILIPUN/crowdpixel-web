# CrowdPixel Lite · Compra y activación en pruebas

La landing comercial conserva su diseño y sus formularios. Este servicio separado solo acepta claves Stripe de pruebas; no permite activar cobros reales. Se construye con `docker build -f trials/Dockerfile.stripe .` y requiere base persistente independiente, configuración privada y el motor de ensayo aislado. No copiar credenciales a Git ni conectar este contenedor con el motor de eventos reales.

El receptor guarda una confirmación verificada de Stripe antes de activar la reserva y generar su código privado. Con LITE_TRIAL_ACTIVATION=1, trial_activation comprueba el motor, crea un trabajo persistente por reserva y envía el acceso una vez desde info@dalstonlabs.es. Los reintentos conservan el identificador de envío; una devolución revoca el acceso. El ensayo previo a la jornada se limita a cinco conexiones.

La API y el área de pruebas viven bajo /api/lite/stripe-test/. El código permite entrar en el área privada. Tras el acceso correcto se emite una cookie Secure/HttpOnly/SameSite=Lax, limitada a esas rutas y a dos horas, para autorizar nuevas compras de prueba. Estas compras y sus correos se limitan a STRIPE_TEST_RECIPIENT. El panel administrativo no se publica. La recuperación de acceso tiene límites por IP y buzón.

La pasarela usa Checkout alojado, precios sin IVA, Stripe Tax y códigos promocionales. Las URLs de retorno conservan el idioma y llevan a la confirmación sobre la landing. El endpoint de resultado devuelve solo estado y desglose, nunca el código ni los datos del cliente.

El motor se prepara desde la copia de desarrollo de CrowdPixel, con su puente Lite y un registro privado obligatorio; los eventos existentes no se conectan a esta prueba. El gateway y el visor se ejecutan en contenedores propios. El puente /internal/lite nunca se enruta públicamente. El visor usa basePath /api/lite/stripe-test/viewer y un gateway exclusivo bajo /api/lite/stripe-test/gateway. La clave pública de validación del modo demo no sustituye la clave privada del puente ni autoriza controles.

Validación: 45 pruebas Python; Checkout real de sandbox SALA por 249 EUR + 52,29 EUR de IVA, total simulado 301,29 EUR; webhook, activación y correo recibido; acceso privado, generación del QR y recepción del efecto por cinco sockets de ensayo. Una sexta conexión se rechaza con 403. Esto no acredita renderizado físico, pruebas de carga, aforo en recinto ni el conjunto de prestaciones comerciales; esas validaciones siguen pendientes antes de cobros reales.

Los correos de información están en español e inglés, conservan las tarifas privadas y usan el archivo oficial del logo. La plantilla compartida está en server/email_design.py. El primer área de prueba es en español. Los recordatorios comerciales y devoluciones reales no se ejecutan en este servicio.
