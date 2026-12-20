# Documento de requisitos del producto (PRD)

## 1. Introducción

Esta aplicacion es una plataforma de mensajeria instantanea ligera y sencilla disenada para pequenos grupos de amigos, disponible inicialmente para iOS y Android. El sistema se centra en chats grupales directos, facilitando compartir mensajes de texto, fotos, videos, enlaces y reacciones, excluyendo intencionalmente notas de voz y videollamadas para preservar la simplicidad. Ademas, ofrece un alto grado de personalizacion visual mediante temas predefinidos o personalizados, fondos de chat y paletas de colores.

## 2. Objetivos

- Proveer una plataforma de mensajeria grupal directa, agil y sin distracciones para dispositivos moviles iOS y Android.
- Facilitar la conexion entre amigos mediante registro unico por credenciales para mayores de 13 anos e incorporacion a grupos por nombre de usuario o enlaces compartidos.
- Permitir una comunicacion enriquecida mediante fotos, videos, enlaces y reacciones a mensajes, manteniendo la aplicacion libre de notas de voz y llamadas en vivo.
- Otorgar flexibilidad estetica a traves de la creacion y seleccion de temas visuales, seleccion de paletas de colores y personalizacion de fondos de pantalla de chats.

## 3. Casos de uso

### CU-01 - Registro e inicio de sesion persistente

**Actor:** Usuario no registrado o recurrente

El usuario crea una cuenta indicando nombre de usuario, contrasena y confirmando tener al menos 13 anos. Tras iniciar sesion, la sesion se mantiene activa en el dispositivo.

### CU-02 - Gestion e incorporacion a grupos

**Actor:** Usuario registrado

Un usuario crea un chat grupal e incorpora a otros miembros buscandolos directamente por su nombre de usuario o compartiendo un enlace de invitacion.

### CU-03 - Intercambio de mensajes multimedia y reacciones

**Actor:** Miembro de un grupo

Los miembros del grupo envian y reciben mensajes de texto, fotos, videos y enlaces, ademas de interactuar anadiendo reacciones a los mensajes existentes.

### CU-04 - Personalizacion visual de la interfaz

**Actor:** Usuario registrado

El usuario aplica temas predefinidos, crea temas personalizados, modifica los colores globales de la interfaz y configura fondos de pantalla especificos para sus chats.

## 4. Historias de usuario

### HU-01 - Registro con verificacion de edad y sesion persistente

**Caso de uso:** CU-01

Como usuario nuevo mayor de 13 anos, quiero crear una cuenta con usuario y contrasena y mantener la sesion abierta, para acceder a mis chats directamente cada vez que abro la aplicacion sin volver a iniciar sesion.

**Criterios de aceptación:**

- El sistema valida que el nombre de usuario no este en uso y que la contrasena cumpla con politicas de seguridad minimas.
- El formulario solicita la confirmacion de tener 13 anos o mas, denegando el registro en caso negativo.
- Una vez completado el registro y primer acceso, los accesos posteriores abren directamente la pantalla principal sin requerir reautenticacion.

### HU-02 - Agregar amigos a chats grupales

**Caso de uso:** CU-02

Como administrador o miembro de un grupo, quiero invitar a mis amigos por nombre de usuario o compartiendo un enlace, para reunirlos de forma rapida en la conversacion.

**Criterios de aceptación:**

- Existe un buscador dentro del grupo que localiza usuarios existentes por su nombre exacto y permite agregarlos al instante.
- El grupo cuenta con una opcion para generar y copiar un enlace de invitacion unico.
- Cualquier usuario con cuenta que abra el enlace de invitacion es anadido automaticamente al chat grupal correspondiente.

### HU-03 - Envio de contenido y reacciones en el chat

**Caso de uso:** CU-03

Como miembro de un grupo, quiero compartir fotos, videos, enlaces y reaccionar a mensajes, para interactuar de forma expresiva con mis amigos sin usar notas de voz.

**Criterios de aceptación:**

- El usuario puede adjuntar archivos de imagen o video desde la galeria del dispositivo movil.
- Los enlaces URL enviados muestran una vista previa basica dentro de la conversacion.
- Los participantes pueden anadir reacciones a cualquier mensaje publicado en el chat.
- La interfaz no incluye botones, opciones ni funcionalidades para grabar notas de voz o iniciar videollamadas.

### HU-04 - Personalizacion estetica y de temas

**Caso de uso:** CU-04

Como usuario de la aplicacion, quiero elegir temas prediseñados o crear los mios propios ajustando fondos y colores, para adaptar la apariencia visual de la aplicacion a mis gustos.

**Criterios de aceptación:**

- El usuario puede alternar entre temas predeterminados de la aplicacion.
- Existe un editor que permite seleccionar colores principales y secundarios para guardar un tema personalizado.
- El usuario puede elegir una imagen o color solido como fondo de pantalla de los chats grupales.
