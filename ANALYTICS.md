# CrowdPixel · GA4 y GTM
GA4 571761074, flujo G-WEG42FC7PD. GTM-K4QFWGK5 v2 activa una etiqueta de Google en inicialización. No añadir una segunda etiqueta de visitas. La web carga GTM solo con consentimiento. El pie de cada página permite retirarlo.

Las solicitudes aceptadas con referencia en /api/lite/leads generan demo_request o tariff_request (incluye PRODUCIDO), con plan y site_language. No se envían referencias ni datos de contacto. Los eventos locales se deduplican durante 24 horas.

La tienda actual solo tiene pagos de prueba. Al habilitar pagos reales, conectar window.cpMetrics?.purchase(order) únicamente después de verificar el cobro en el servidor, fuera de la lógica que entrega el pedido. Pasar state paid, livemode true, sandbox 0, currency EUR, plan SALA/CLUB/STAGE, transaction_id opaco y único del pedido y subtotal, discount, tax y total en céntimos. No pasar identificadores de sesión de Stripe. Revalidar entonces en DebugView. No hay un emisor de compras reales en el servicio de pruebas.

Para probar localmente con Chrome y Playwright, ejecutar desde la raíz con PYTHONPATH=. python3 tools/check_measurement.py. Se interceptan las solicitudes de red y se usan respuestas simuladas.
