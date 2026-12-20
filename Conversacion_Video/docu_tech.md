# Documento técnico

## 1. Contexto y restricciones

Plataforma de mensajería instantánea ligera para iOS y Android orientada a grupos reducidos, con intercambio de texto, multimedia (fotos, videos), enlaces con previsualización y reacciones, descartando explícitamente notas de voz y videollamadas. La aplicación móvil debe mantener un bajo consumo de recursos de batería y memoria, implementando una política configurable por el usuario para cerrar o mantener la app en segundo plano tras aproximadamente 2 minutos de inactividad. El backend se orienta a una arquitectura asíncrona coordinada, con necesidad de garantizar tiempos de respuesta ágiles, persistencia segura y entrega de notificaciones en tiempo real.

## 2. Tecnologías seleccionadas

### Node.js

**Función:** Entorno de ejecución de backend para la lógica de servidor y coordinación de red.

**Justificación:** Permite gestionar operaciones de entrada y salida no bloqueantes mediante su bucle de eventos, siendo óptimo para la coordinación de servicios asíncronos y conexiones concurrentes según la ficha técnica de Node.js.

**Estado:** Confirmada

### Express

**Función:** Framework web para estructuración de endpoints API REST y gestión de middleware de autenticación y validación.

**Justificación:** Aporta una estructura flexible para organizar rutas, separar reglas de negocio del transporte HTTP y validar entradas de usuario antes del procesamiento, conforme al documento técnico de Express.

**Estado:** Recomendada

### Redis

**Función:** Gestión de estado temporal, caché de sesiones y distribución ligera de eventos internos mediante Pub/Sub.

**Justificación:** Permite acceso rápido a datos temporales en memoria y desacoplamiento en la distribución de eventos entre instancias sin penalizar el almacenamiento principal, de acuerdo con la ficha de Redis.

**Estado:** Recomendada

### React Native

**Función:** Desarrollo de la interfaz de usuario móvil multiplataforma para iOS y Android.

**Justificación:** Propuesta por el cliente para soporte móvil compartido. El corpus documenta React para gestión de estado y componentes interactivos puros, pero la implementación nativa móvil requiere verificación externa fuera del corpus.

**Estado:** Propuesta

### WebSockets / FCM / MongoDB / AWS S3 / Render

**Función:** Comunicación bidireccional en tiempo real, notificaciones push móviles, base de datos de documentos, almacenamiento de objetos multimedia y plataforma de despliegue en la nube.

**Justificación:** Mencionadas como preferencias por el usuario para el transporte de mensajes, avisos push, persistencia de chats/usuarios, almacenamiento de adjuntos y alojamiento, pero carecen de documentación de referencia en el corpus técnico disponible.

**Estado:** Pendiente de validación

## 3. Organización e integración

La solución se articula separando la interfaz móvil cliente del backend de servicios. Node.js y Express asumen la exposición de contratos de API estructurados para registro, autenticación persistente y gestión de grupos, mientras que la coordinación de eventos efímeros y sincronización puede apoyarse en Redis para pub/sub o caché temporal. Las transacciones multimedia y la persistencia de mensajes deben integrarse mediante adaptadores desacoplados, estableciendo tiempos límite de espera (timeouts), validación estricta de esquemas en servidor y manejo explícito de errores e idempotencia en reintentos, conforme a las buenas prácticas de integración arquitectónica.

## 4. Reglas de desarrollo

- Separar rigurosamente la lógica de negocio del transporte de red y de los controladores de interfaz.
- Validar exhaustivamente en el servidor todos los datos de entrada, tamaños de carga y permisos de acceso, independientemente de las comprobaciones hechas en el cliente.
- Mantener el renderizado de interfaz libre de efectos secundarios y gestionar el estado local sin duplicar referencias válidas.
- Establecer manejo explícito de errores asíncronos, límites de tiempo de espera y un proceso de apagado ordenado de conexiones.
- Evitar bloquear el bucle de eventos de Node.js delegando o limitando tareas de cómputo intensivo o procesamiento de archivos pesados.
- No almacenar secretos, credenciales de infraestructura o claves privadas en el código cliente ni exponerlos en respuestas públicas.
- Adoptar criterios de accesibilidad verificables (siguiendo WCAG) que aseguren etiquetado claro, contrastes visuales adecuados en la personalización de temas y navegación accesible.

## 5. Fuentes técnicas

- **02_backend/nodejs.md:** Fundamentación del entorno de ejecución, gestión asíncrona mediante bucle de eventos y criterios de concurrencia.
- **02_backend/express.md:** Directrices de enrutamiento, arquitectura de middleware, separación de lógica y buenas prácticas de seguridad para APIs.
- **09_calidad_y_operacion/redis.md:** Uso de almacenamiento en memoria para estado compartido, sesiones, soporte de Pub/Sub y políticas de expulsión y durabilidad.
- **03_frontend/react.md:** Principios de componentes, pureza en el renderizado, reglas de hooks y separación de interfaz respecto a lógica de negocio.
- **10_seleccion_e_integracion/requisitos_no_funcionales_y_decisiones_tecnicas.md:** Marco para definición de requisitos no funcionales, criterios de calidad verificables y registro de decisiones de arquitectura (ADR).
- **10_seleccion_e_integracion/combinaciones_tecnologicas_y_criterios_de_integracion.md:** Pautas de desacoplamiento, trazabilidad, contratos de integración, idempotencia y delimitación de dependencias operativas.
- **01_lenguajes_y_fundamentos_web/accesibilidad_web.md:** Criterios de accesibilidad WCAG 2.2 para interacción, formularios y presentación adaptable de contenido dinámico.

## 6. Decisiones pendientes

- Validación y especificación técnica de la biblioteca o motor de WebSockets para Node.js, ya que no está contemplado en el corpus.
- Evaluación y definición de la base de datos documental (MongoDB) y servicio de almacenamiento de objetos (AWS S3), ausentes en la documentación técnica provista.
- Definición de la biblioteca y configuración del cliente multiplataforma React Native para la gestión de ciclo de vida en segundo plano (cierre a los 2 minutos) en iOS y Android.
- Selección y configuración del proveedor de notificaciones push (FCM) y de la plataforma de alojamiento (Render), que no cuentan con fichas de referencia en el corpus.
- Concreción de métricas e indicadores de rendimiento cuantificables (latencia de entrega de mensajes, tiempo máximo de subida multimedia y umbrales de consumo de memoria).