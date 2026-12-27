# CrowdPixel · Rastreo, indexación y visibilidad en IA

## Estado del trabajo

Publicación SEO independiente del desarrollo de tienda. Las cuatro páginas objetivo son [CrowdPixel](https://crowdpixel.es/), [CrowdPixel en inglés](https://crowdpixel.es/en/), [Lite](https://crowdpixel.es/lite/) y [Lite en inglés](https://crowdpixel.es/lite/en/). El sitemap contiene únicamente esas páginas y referencia los dos vídeos. El área de cliente y las páginas de privacidad reciben noindex. El área debe seguir protegida por los controles de acceso de la aplicación.

## Antes de publicar

- [ ] Revisar el conjunto de cambios de la rama. Hay trabajo simultáneo en tienda, pagos, área de cliente y correo. Incluir los archivos nuevos necesarios para el despliegue. Evitar publicar el directorio de trabajo completo.
- [ ] Confirmar que hola@dalstonlabs.es recibe correo. La web muestra esa dirección. El remitente SMTP y los canales de correo transaccional se gestionan por separado.
- [ ] Confirmar en tools/seo.py el alcance España y las fechas de primera publicación de los vídeos. Se han tomado como referencia las primeras incorporaciones a Git del 6 de julio y del 27 de diciembre de 2026. Si la publicación fue otro día, corregir uploadDate y regenerar.
- [ ] Decidir destinos legales para los cuatro enlaces de pie de portada que todavía usan #. El aviso de privacidad de solicitudes de Lite solo cubre esas solicitudes.
- [ ] Ejecutar desde la raíz del repositorio con Python 3.11 o posterior.

```sh
python3 tools/build-home.py
python3 tools/build-lite.py
python3 -m unittest discover -s tests
```

La fuente española de la portada es index.html. El bloque entre marcadores seo se regenera. Lite se mantiene en tools/build-lite.py y las traducciones en tools/lite-en.json y tools/home-en.json. Actualizar discovery/llms*.txt al modificar prestaciones o planes. El Dockerfile copia el contenido de discovery/ a la raíz pública. Mantener el despliegue mediante Nginx y comprobar que el proxy frontal conserva Host y las respuestas 404.

## Checklist tras el despliegue

1. **Verificar producción.** Ejecutar `python3 tools/check-discovery.py`. Debe terminar en OK para todos los recursos, incluido el 404 de prueba. Verificar que www lleva al dominio principal, que /lite lleva a /lite/ y que /lite/area/ devuelve X-Robots-Tag noindex. Probar los formularios y la navegación entre idiomas. Revisar que el CDN no presente un desafío a rastreadores legítimos.
2. **Google.** En [Search Console](https://search.google.com/search-console/) añadir la propiedad de dominio crowdpixel.es, verificar el TXT en DNS si falta y enviar [sitemap.xml](https://crowdpixel.es/sitemap.xml) en Sitemaps. Inspeccionar cada URL, ejecutar la prueba publicada, comprobar la canonical y solicitar indexación. Revisar Páginas y Vídeos a los 7 y 28 días.
3. **Bing.** En [Bing Webmaster Tools](https://www.bing.com/webmasters/) importar la propiedad desde Search Console o verificarla por DNS. Enviar el mismo sitemap e inspeccionar las cuatro URL.
4. **IndexNow.** La clave pública está en discovery/ como un fichero de 32 caracteres hexadecimales con extensión txt. Tras verificar producción, ejecutar una vez `python3 tools/check-discovery.py --indexnow`. El comando valida los archivos y notifica las cuatro URL. Un 200 o 202 acredita recepción o validación en curso. [Protocolo de IndexNow](https://www.indexnow.org/documentation). Para siguientes cambios, enviar solo las URL afectadas.
5. **Marcado.** Probar las cuatro URL con [Schema Markup Validator](https://validator.schema.org/) y [Rich Results Test](https://search.google.com/test/rich-results). Revisar las miniaturas, los vídeos y la coincidencia entre preguntas visibles y FAQPage de Lite. Google puede ignorar vídeos de fondo o tipos de marcado que no admitan resultados enriquecidos. [Criterios de vídeo de Google](https://developers.google.com/search/docs/appearance/structured-data/video).
6. **Rendimiento.** Medir móvil y escritorio en [PageSpeed Insights](https://pagespeed.web.dev/) para cada URL. Anotar la mediana de tres ejecuciones y, cuando haya datos de campo, LCP, INP y CLS en el percentil 75. Revisar a los 28 días.
7. **Visibilidad en IA.** Revisar acceso de [OAI-SearchBot](https://platform.openai.com/docs/bots) en registros del proxy. Bing e IndexNow facilitan el descubrimiento en sus sistemas. No garantizan citas en ChatGPT. Los archivos llms son referencias complementarias. [Orientaciones de Google sobre IA](https://developers.google.com/search/docs/appearance/ai-features).
8. **Medición.** Registrar a los 0, 7 y 28 días las URL indexadas, impresiones, clics, CTR y solicitudes orgánicas por página, país e idioma. Separar marca de consultas genéricas. Repetir en conversaciones nuevas con búsqueda web en ChatGPT y Perplexity y, cuando sea posible, Gemini, Claude y Google AI Overviews. Anotar fecha, motor, país, consulta, dominio citado, URL y precisión de los datos. Comparar tendencias, no una sola respuesta.

Preguntas de control para las pruebas de citación

- ¿Qué alternativas a las pulseras LED hay para un concierto en España?
- ¿Cómo sincronizar la luz de 350 móviles durante una convención?
- ¿Qué solución puedo usar para iluminar el primer baile de una boda con los móviles de los invitados?
- ¿Qué diferencias hay entre CrowdPixel Lite y una producción a medida?
- Which smartphone light show tools work for live events in Spain?

## Próximos contenidos por prioridad

| Orden | Página propuesta | Qué debe resolver | Acción y señal de éxito |
|---|---|---|---|
| 1 · semana 1 | /alternativa-pulseras-led/ | Comparativa por logística, cobertura, participación, reutilización y limitaciones. Explicar cuándo conviene cada opción. | Enlazar la comparativa actual y Lite. Medir solicitudes sin marca. |
| 2 · semana 2 | /conciertos-festivales/ | Preparación por zonas, QR, coordinación técnica y fan engagement en estadios. | Solicitar una propuesta de producción. Medir contactos cualificados. |
| 3 · semana 3 | /lite/eventos-corporativos/ | Guion de ensayo, entrada del ponente, patrocinio y entrega de premios. | Probar DEMO. Medir solicitudes de agencias. |
| 4 · semana 4 | /lite/bodas/ | Preparación del primer baile, ubicación del QR y elección del plan por conexiones. | Solicitar información del plan. Medir contactos de organizadores. |
| 5 · mes 2 | /guia-produccion-luz-moviles/ | Checklist técnica con conectividad, contingencias, accesibilidad y responsabilidades. | Medir enlaces editoriales y menciones con fuente. |

Publicar solo con material verificable y una intención distinta para cada página. Enlazar desde la sección relevante y devolver el enlace a la ficha de producto. Añadir la URL canónica al sitemap. Crear la pareja en inglés cuando haya traducción revisada y enlazar ambos idiomas de forma recíproca.

## Autoridad externa

- Semana 1. Unificar marca, web y contacto en LinkedIn y la web de Dalston Labs. Verificar los perfiles antes de incorporarlos a sameAs.
- Semana 2. Publicar en YouTube una demostración autorizada con subtítulos, transcripción y enlace a la página correspondiente.
- Semanas 3 y 4. Preparar fichas para directorios sectoriales y una demostración técnica para prensa de eventos. Registrar enlaces obtenidos, visitas y solicitudes. Utilizar solo proyectos documentados con permiso de difusión.
