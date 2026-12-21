# 101_SpecLab — Asistente para definir productos de software

**101_SpecLab** es un asistente conversacional que transforma una idea de software en un documento de requisitos del producto (PRD) y una propuesta técnica. A través de una conversación guiada, ayuda a definir qué se quiere construir y cómo se podría desarrollar.

Proyecto realizado por **José Alfredo López José** para el Laboratorio 3 de Procesamiento del Lenguaje Natural (PLNA).

## Aplicación online

La aplicación está desplegada en Streamlit Community Cloud:

**[Acceder a 101_SpecLab](https://101speclabtemplate-linterni.streamlit.app/)**

Para utilizar el asistente, introduce tu propia API Key de Google Gemini en la barra lateral. No es necesario instalar nada cuando se utiliza la versión online.

## Funcionalidades

- Conversación guiada para definir los requisitos de un producto software.
- Generación de un PRD con introducción, objetivos, casos de uso e historias de usuario con criterios de aceptación.
- Definición de preferencias y restricciones tecnológicas.
- Generación de un documento técnico con tecnologías, justificaciones, criterios de desarrollo, fuentes y decisiones pendientes.
- Recuperación selectiva de información técnica mediante RAG y ChromaDB.
- Validación de documentos mediante Pydantic.
- Revisión de documentos sin perder la última versión válida.
- Descarga del PRD y del documento técnico en Markdown.
- Exportación de las historias de usuario en CSV compatible con la importación en Jira (ampliación opcional).
- Guardado y recuperación de sesiones completas en JSON.
- Importación de un PRD previamente exportado para continuar desde la fase técnica.

El objetivo de SpecLab es definir el producto y su propuesta técnica, no generar automáticamente el código de la aplicación descrita.

## Tecnologías utilizadas

| Tecnología | Función |
| --- | --- |
| Python | Desarrollo y control del flujo de la aplicación. |
| Streamlit | Interfaz web y gestión del estado de la sesión. |
| LangChain | Cadenas de conversación, generación estructurada y recuperación documental. |
| Google Gemini | Modelo de lenguaje y generación de embeddings mediante su API. |
| Pydantic | Definición y validación de los documentos y las sesiones importadas. |
| ChromaDB | Almacenamiento y búsqueda de los documentos indexados. |

## Instalación y ejecución en local

### 1. Requisitos previos

- Python 3.12 (versión utilizada durante el desarrollo y despliegue).
- Git, si se quiere clonar el repositorio. También se puede descargar el código desde GitHub como ZIP.
- Conexión a Internet y una API Key válida de Google Gemini, disponible en [Google AI Studio](https://aistudio.google.com/apikey).

### 2. Descargar el proyecto

Abre una terminal y ejecuta:

```bash
git clone https://github.com/linterniGamer/101_SpecLab_template.git
cd 101_SpecLab_template
```

Si has descargado el ZIP desde GitHub, extrae su contenido y abre la terminal dentro de la carpeta que contiene `app.py` y `requirements.txt`.

### 3. Crear el entorno virtual e instalar las dependencias

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si no tienes disponible el comando `py`, utiliza `python -m venv .venv`, comprobando antes que corresponde a Python 3.12.

Se utiliza directamente el ejecutable del entorno virtual para evitar problemas con las políticas de ejecución de PowerShell al activar el entorno.

**Linux y macOS**

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
```

### 4. Preparar la base de datos vectorial (si es necesario)

La aplicación consulta una base persistente de ChromaDB situada en la carpeta `chroma_db/`. Si el repositorio ya contiene la base completa y es compatible con las dependencias instaladas, puedes pasar directamente al siguiente paso.

Si la base no existe o has modificado el corpus de documentación, ejecuta el indexador:

**Windows**

```powershell
.\.venv\Scripts\python.exe indexador.py
```

**Linux y macOS**

```bash
./.venv/bin/python indexador.py
```

El indexador solicita la API Key mediante una entrada oculta cuando no está definida la variable de entorno `GOOGLE_API_KEY`. Lee los documentos Markdown de `corpus/`, genera los embeddings y crea la colección `speclab` en ChromaDB. Este paso puede realizar llamadas de pago a la API de Gemini y reconstruye la colección existente si se vuelve a ejecutar.

Conserva la carpeta `chroma_db/` completa, incluyendo `chroma.sqlite3` y los demás archivos generados. No es necesario volver a indexar el corpus cada vez que se inicia la aplicación.

### 5. Ejecutar SpecLab

**Windows**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Linux y macOS**

```bash
./.venv/bin/python -m streamlit run app.py
```

Streamlit mostrará en la terminal la dirección local de la aplicación, normalmente:

```text
http://localhost:8501
```

Abre esa dirección en el navegador e introduce tu API Key de Google en la barra lateral. Para detener la ejecución, pulsa `Ctrl+C` en la terminal.

## Cómo utilizar la aplicación

1. Introduce tu API Key y selecciona el modelo de Gemini. También puedes ajustar la temperatura y el número de documentos que se recuperarán del corpus.
2. Describe una idea de software. SpecLab formulará preguntas para aclarar los requisitos.
3. Pulsa **Generar PRD** una vez definida la idea. El documento se mostrará en la pestaña PRD.
4. Si necesitas modificar algún requisito, utiliza **Revisar requisitos del producto** y vuelve a generar el PRD.
5. En la fase técnica, indica las tecnologías que prefieres y cualquier restricción adicional.
6. Pulsa **Generar documento técnico**. El asistente recuperará información relevante del corpus a través del RAG.
7. Consulta las fuentes recuperadas y descarga los documentos y las historias de usuario.

Por ejemplo, puedes comenzar con: «Quiero desarrollar una aplicación de mensajería instantánea más sencilla que Discord o WhatsApp, orientada a pequeños grupos de amigos».

## Guardado y recuperación de sesiones

La barra lateral incluye el apartado **Guardar y recuperar**:

| Opción | Descripción |
| --- | --- |
| Guardar sesión (JSON) | Descarga `sesion_speclab.json` con el historial, la fase, las preferencias, los documentos, las fuentes y su estado de actualización. |
| Recuperar sesión | Importa un JSON de sesión para continuar el trabajo anterior. Reconstruye las descargas a partir de los datos guardados. |
| Importar PRD | Recupera un `PRD.md` exportado por SpecLab, conserva sus requisitos e identificadores y permite continuar directamente con la fase técnica. |

La recuperación no requiere realizar llamadas a Gemini. La importación sustituye el estado actual, por lo que conviene guardar previamente cualquier trabajo que se quiera conservar.

La importación de PRD no recupera los mensajes originales de la conversación ni las preferencias técnicas anteriores; para ello se debe utilizar el JSON de sesión. El importador admite el formato Markdown generado por esta aplicación, no cualquier documento Markdown.

La API Key introducida en el campo de configuración no se incluye en el archivo de sesión. No introduzcas credenciales en el chat ni en los documentos. En una nueva sesión de Streamlit tendrás que introducir tu clave de nuevo.

## Exportación CSV para Jira (ampliación opcional)

El botón **Descargar historias de usuario (CSV)** permite descargar el archivo `historias_usuario.csv` a partir del PRD validado, sin realizar otra llamada al modelo.

El CSV contiene una fila por historia de usuario, con codificación UTF-8 y los siguientes campos:

| Campo del CSV | Campo de Jira | Contenido |
| --- | --- | --- |
| `Issue Type` | Tipo de incidencia | `Story` (historia de usuario). |
| `Summary` | Resumen | Identificador y título de la historia (por ejemplo, `HU-01 - Enviar mensaje`). |
| `Description` | Descripción | Caso de uso asociado, enunciado y criterios de aceptación. |

Para importarlo, selecciona el CSV en la opción de importación de Jira, utiliza UTF-8 y coma como separador, y asigna las tres columnas a los campos correspondientes. El proyecto de destino debe admitir el tipo de incidencia Story (o su equivalente).

No es necesaria una conexión directa a la API de Jira.

## Estructura del proyecto

| Archivo o carpeta | Descripción |
| --- | --- |
| `app.py` | Interfaz de Streamlit, historial, estado de sesión y control de las fases. |
| `config.py` | Configuración de rutas, modelos y parámetros de recuperación. |
| `esquemas.py` | Modelos Pydantic del PRD y del documento técnico. |
| `prompts.py` | Plantillas de instrucciones para las cadenas de LangChain. |
| `cadenas.py` | Conversación y generación estructurada de los documentos. |
| `indexador.py` | Lectura e indexación del corpus en la base vectorial. |
| `rag.py` | Recuperación de información técnica y fuentes mediante ChromaDB. |
| `exportadores.py` | Conversión de los documentos a Markdown y las historias de usuario a CSV. |
| `sesiones.py` | Validación, exportación e importación de sesiones y recuperación de PRD. |
| `corpus/` | Documentación técnica de referencia proporcionada en la práctica. |
| `chroma_db/` | Base vectorial persistente, generada por el indexador. |
| `requirements.txt` | Dependencias necesarias para ejecutar el proyecto. |

## Funcionamiento del RAG

El corpus técnico de la plantilla original contiene 46 documentos Markdown sobre lenguajes, backend, frontend, bases de datos, recuperación de información, APIs, arquitectura, seguridad y buenas prácticas.

Cada Markdown se indexa como un documento completo mediante el modelo `gemini-embedding-001`, conservando su procedencia. Cuando se solicita el documento técnico, SpecLab utiliza el PRD y las preferencias del usuario para buscar los documentos más relevantes en ChromaDB y proporcionar su contenido al modelo de lenguaje.

La recuperación es selectiva: no se consulta la base vectorial durante cada mensaje de la conversación ni al descargar o recuperar documentos. El contexto recuperado ayuda a fundamentar las recomendaciones, pero estas deben revisarse antes de llevarlas a producción.

## Resolución de problemas

| Problema | Solución |
| --- | --- |
| No se encuentra la base vectorial. | Comprueba que existe `chroma_db/chroma.sqlite3`. Si falta o la base es incompatible, ejecuta el indexador. |
| No se encuentra algún módulo de Python. | Instala las dependencias en el entorno virtual y ejecuta Streamlit con el Python de ese mismo entorno. |
| Error al utilizar Gemini. | Comprueba que la clave introducida es la API Key real, que está habilitada y que dispone de cuota suficiente. |
| Se pierde la sesión al recargar la página o reiniciar el servidor. | Recupera el JSON de sesión que hayas guardado, o importa el PRD exportado para continuar con la fase técnica. |
| Las tildes o la ñ se muestran mal al abrir el CSV en Excel. | Importa el CSV seleccionando la codificación UTF-8. |

## Credenciales y seguridad

No se deben publicar claves de API, archivos `.env`, secretos de Streamlit, sesiones privadas ni entornos virtuales en GitHub. Cada usuario utiliza su propia API Key, y las llamadas a Gemini están sujetas a las cuotas y condiciones de su cuenta.

## Créditos

Este proyecto se ha desarrollado a partir de la [plantilla original 101_SpecLab de Ricardo Moya](https://github.com/RicardoMoya/101_SpecLab_template), incluyendo su corpus técnico de referencia.
