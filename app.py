import os
import streamlit as st

from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from config import MODELOS, TEMPERATURE, SEARCH_K, CHROMA_DB_PATH
from cadenas import responder_conversacion, generar_prd, generar_documento_tecnico
from exportadores import prd_a_markdown, documento_tecnico_a_markdown, historias_a_csv
from rag import recuperar_documentos
from esquemas import PRD, DocumentoTecnico
from sesiones import guardar_sesion, recuperar_sesion, importar_prd


def aplicar_estilos():
    # Personalizamos la apariencia de SpecLab.
    st.markdown("""
        <style>
        h1 {
            color: #60A5FA;
            font-weight: 800;
            letter-spacing: -1px;
        }
        h2, h3 {
            color: #93C5FD;
            font-weight: 600;
        }
        [data-testid="stSidebar"] {
            border-right: 1px solid #334155;
        }
        [data-testid="stChatMessage"] {
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 15px;
            margin-bottom: 10px;
        }
        [data-testid="stChatMessageAvatarAssistant"] {
            background-color: #2563EB;
        }
        [data-testid="stChatMessageAvatarUser"] {
            background-color: #7C3AED;
        }
        .stButton button {
            border-radius: 8px;
            transition: all 0.2s ease;
        }
        .stButton button:hover:not(:disabled) {
            border-color: #60A5FA;
            color: #60A5FA;
            background-color: #263750;
        }
        .stDownloadButton button {
            border: 1px solid #8B5CF6;
            border-radius: 8px;
        }
        .stDownloadButton button:hover {
            color: #C4B5FD;
            background-color: #312E51;
        }
        [data-testid="stTabs"] button {
            font-weight: 600;
        }
        hr {
            border-color: #334155;
        }
        </style>
    """, unsafe_allow_html=True)


st.set_page_config(page_title="101_SpecLab", page_icon="🧭", layout="wide")
aplicar_estilos()
st.title("101_SpecLab")
st.markdown(":blue[**PRODUCT DESIGN**] · :violet[**TECHNICAL SPECIFICATION**]")
st.caption("De la idea al producto. Asistente inteligente de requisitos de software.")


def iniciar_estado():
    # Inicializamos la información de la sesión.
    valores = {
        "mensajes": [{
            "rol": "assistant",
            "contenido": "Soy SpecLab, tu asistente para definir productos de software. Cuéntame qué aplicación quieres crear.",
            "fase": "producto"
        }],
        "fase": "producto",
        "preferencias_tecnicas": [],
        "prd": None,
        "prd_markdown": None,
        "documento_tecnico": None,
        "documento_tecnico_markdown": None,
        "historias_csv": None,
        "fuentes_recuperadas": [],
        "documento_tecnico_pendiente": False,
        "prd_pendiente": False,
        "error": None,
        "mensaje_exito": None
    }

    for clave, valor in valores.items():
        st.session_state.setdefault(clave, valor)


def obtener_historial(fase=None):
    # Convertimos los mensajes de Streamlit a mensajes de LangChain.
    historial = []

    for mensaje in st.session_state.mensajes:
        if fase is None or mensaje["fase"] == fase:
            if mensaje["rol"] == "user":
                historial.append(HumanMessage(content=mensaje["contenido"]))
            elif mensaje["rol"] == "assistant":
                historial.append(AIMessage(content=mensaje["contenido"]))

    return historial


def agregar_mensaje(rol, contenido):
    # Añadimos un mensaje al historial de la conversación.
    st.session_state.mensajes.append({
        "rol": rol,
        "contenido": contenido,
        "fase": st.session_state.fase
    })


def reiniciar_sesion():
    # Eliminamos la información de la sesión anterior.
    st.session_state.clear()


def limpiar_notificaciones():
    st.session_state.error = None
    st.session_state.mensaje_exito = None


def registrar_error(error, api_key):
    # Evitamos mostrar la clave de API en los mensajes de error.
    mensaje = str(error)

    if api_key:
        mensaje = mensaje.replace(api_key, "[API Key oculta]")

    st.session_state.error = mensaje


# Inicializamos el estado de Streamlit.
iniciar_estado()


# CONFIGURACIÓN DE LA BARRA LATERAL

st.sidebar.header(":blue[Configuración]")

api_key = st.sidebar.text_input(
    "API Key de Google",
    value=os.environ.get("GOOGLE_API_KEY", ""),
    type="password"
).strip()

modelo = st.sidebar.selectbox("Modelo", MODELOS)

temperatura = st.sidebar.slider(
    "Temperatura",
    min_value=0.0,
    max_value=1.0,
    value=TEMPERATURE,
    step=0.1
)

k = st.sidebar.number_input(
    "Documentos a recuperar",
    min_value=1,
    max_value=10,
    value=SEARCH_K
)

st.sidebar.divider()


# GUARDADO Y RECUPERACIÓN DE SESIONES

with st.sidebar.expander("Guardar y recuperar"):
    st.caption("Guarda tu trabajo o recupera un PRD sin volver a consultar el modelo.")

    try:
        json_sesion = guardar_sesion(st.session_state)
        st.download_button(
            label="Guardar sesión (JSON)",
            data=json_sesion,
            file_name="sesion_speclab.json",
            mime="application/json",
            key="descargar_sesion"
        )
    except ValueError:
        st.warning("No se ha podido guardar el estado de la sesión.")

    tipo_importacion = st.radio(
        "Importar",
        ["Sesión completa (JSON)", "PRD (Markdown)"],
        key="tipo_importacion"
    )
    es_sesion = tipo_importacion == "Sesión completa (JSON)"
    archivo_importado = st.file_uploader(
        "Selecciona el archivo",
        type=["json"] if es_sesion else ["md"],
        key="archivo_sesion" if es_sesion else "archivo_prd"
    )
    st.caption("La importación sustituye el trabajo actual. La API Key no se incluye en el archivo.")

    if st.button(
        "Recuperar sesión" if es_sesion else "Importar PRD",
        disabled=archivo_importado is None,
        key="confirmar_importacion"
    ):
        try:
            datos = archivo_importado.getvalue()
            nuevo_estado = recuperar_sesion(datos) if es_sesion else importar_prd(datos)

            # Solo se modifica el estado después de validar el archivo completo.
            # No se modifican los widgets de configuración ni la API Key.
            st.session_state.update(nuevo_estado)
            st.session_state.mensaje_exito = (
                "Sesión recuperada correctamente."
                if es_sesion else "PRD importado correctamente. Puedes continuar con la fase técnica."
            )
            st.rerun()
        except ValueError as error:
            st.error(str(error))

st.sidebar.divider()


# CONTROL DE LAS FASES

if st.sidebar.button("Revisar requisitos del producto"):
    st.session_state.fase = "producto"

if st.sidebar.button(
    "Continuar con la fase técnica",
    disabled=st.session_state.prd is None or st.session_state.prd_pendiente
):
    st.session_state.fase = "tecnica"

if st.session_state.fase == "producto":
    st.sidebar.info("Fase actual: definición del producto")
else:
    st.sidebar.info("Fase actual: definición técnica")

st.sidebar.divider()

st.sidebar.button("Nueva sesión", on_click=reiniciar_sesion)


# CONFIGURACIÓN DEL MODELO
llm = None

if api_key:
    try:
        llm = ChatGoogleGenerativeAI(
            model=modelo,
            google_api_key=api_key,
            temperature=float(temperatura)
        )
    except Exception as error:
        registrar_error(error, api_key)
else:
    st.warning("Introduce una API Key de Google para utilizar el asistente.")


# MOSTRAMOS LAS NOTIFICACIONES

if st.session_state.error:
    st.error(st.session_state.error)

if st.session_state.mensaje_exito:
    st.success(st.session_state.mensaje_exito)


# ORGANIZACIÓN DE LA INTERFAZ

columna_chat, columna_documentos = st.columns([1, 1])


# COLUMNA DE CONVERSACIÓN

with columna_chat:
    st.subheader(":blue[Conversación]")

    # Mostramos los mensajes almacenados.
    for mensaje in st.session_state.mensajes:
        with st.chat_message(mensaje["rol"]):
            st.markdown(mensaje["contenido"])

    # Entrada de mensajes del usuario.
    mensaje_usuario = st.chat_input(
        "Escribe tu mensaje...",
        disabled=llm is None
    )

    if mensaje_usuario and llm is not None:
        limpiar_notificaciones()

        # Obtenemos el historial antes de añadir el nuevo mensaje.
        historial = obtener_historial()
        agregar_mensaje("user", mensaje_usuario)

        # Guardamos las preferencias o marcamos documentos pendientes.
        if st.session_state.fase == "tecnica":
            st.session_state.preferencias_tecnicas.append(mensaje_usuario)

            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True
        else:
            if st.session_state.prd is not None:
                st.session_state.prd_pendiente = True

            if st.session_state.documento_tecnico is not None:
                st.session_state.documento_tecnico_pendiente = True

        # Generamos la respuesta del asistente.
        try:
            with st.spinner("SpecLab está pensando..."):
                respuesta = responder_conversacion(
                    mensaje_usuario,
                    historial,
                    st.session_state.fase,
                    llm
                )

            agregar_mensaje("assistant", respuesta)

        except Exception as error:
            registrar_error(error, api_key)

        st.rerun()

    st.divider()

    # GENERACIÓN DEL PRD

    if st.session_state.fase == "producto":
        hay_idea = False

        for mensaje in st.session_state.mensajes:
            if mensaje["rol"] == "user" and mensaje["fase"] == "producto":
                hay_idea = True

        if st.button(
            "Generar PRD",
            type="primary",
            disabled=llm is None or not hay_idea
        ):
            limpiar_notificaciones()

            try:
                with st.spinner("Generando documento de requisitos..."):
                    historial = obtener_historial("producto")
                    prd = generar_prd(historial, llm)
                    prd = PRD.model_validate(prd)

                    markdown = prd_a_markdown(prd)
                    csv = historias_a_csv(prd)

                    # Guardamos los resultados después de generarlos correctamente.
                    st.session_state.prd = prd
                    st.session_state.prd_markdown = markdown
                    st.session_state.historias_csv = csv
                    st.session_state.prd_pendiente = False

                    if st.session_state.documento_tecnico is not None:
                        st.session_state.documento_tecnico_pendiente = True

                    st.session_state.fase = "tecnica"

                    agregar_mensaje(
                        "assistant",
                        "He generado el PRD correctamente. Ahora podemos definir las tecnologías y restricciones técnicas del producto."
                    )

                    st.session_state.mensaje_exito = "PRD generado correctamente."

            except Exception as error:
                registrar_error(error, api_key)

            st.rerun()

    # GENERACIÓN DEL DOCUMENTO TÉCNICO

    if st.session_state.fase == "tecnica":
        # ChromaDB persistente debe incluirse en el repositorio del despliegue.
        # Avisamos antes de iniciar una operación que no puede completarse.
        base_disponible = (CHROMA_DB_PATH / "chroma.sqlite3").is_file()
        if not base_disponible:
            st.warning(
                "No se encuentra la base vectorial (chroma_db). "
                "Ejecuta indexador.py en local y sube la carpeta completa a GitHub."
            )

        if st.button(
            "Generar documento técnico",
            type="primary",
            disabled=(llm is None or st.session_state.prd is None
                      or st.session_state.prd_pendiente or not base_disponible)
        ):
            limpiar_notificaciones()

            try:
                with st.spinner("Recuperando información y generando documento técnico..."):
                    preferencias = str("\n".join(st.session_state.preferencias_tecnicas))

                    if not preferencias:
                        preferencias = "El usuario no ha indicado preferencias técnicas."

                    consulta = st.session_state.prd_markdown + "\n\n" + preferencias

                    contexto, fuentes = recuperar_documentos(consulta, api_key, k)

                    documento = generar_documento_tecnico(
                        st.session_state.prd_markdown,
                        preferencias,
                        contexto,
                        llm
                    )

                    documento = DocumentoTecnico.model_validate(documento)
                    markdown = documento_tecnico_a_markdown(documento)

                    # Guardamos los resultados después de generarlos correctamente.
                    st.session_state.documento_tecnico = documento
                    st.session_state.documento_tecnico_markdown = markdown
                    st.session_state.fuentes_recuperadas = fuentes
                    st.session_state.documento_tecnico_pendiente = False

                    agregar_mensaje(
                        "assistant",
                        "He generado el documento técnico. Puedes consultarlo y descargarlo desde el panel de documentos."
                    )

                    st.session_state.mensaje_exito = "Documento técnico generado correctamente."

            except Exception as error:
                registrar_error(error, api_key)

            st.rerun()


# COLUMNA DE DOCUMENTOS

with columna_documentos:
    st.subheader(":violet[Documentos generados]")

    pestana_prd, pestana_tecnica = st.tabs(["PRD", "Documento técnico"])

    # VISUALIZACIÓN DEL PRD

    with pestana_prd:
        if st.session_state.prd_markdown is not None:
            if st.session_state.prd_pendiente:
                st.warning("El PRD está pendiente de actualización.")

            st.markdown(st.session_state.prd_markdown)

            st.download_button(
                label="Descargar PRD",
                data=st.session_state.prd_markdown,
                file_name="PRD.md",
                mime="text/markdown"
            )

            st.download_button(
                label="Descargar historias de usuario (CSV)",
                data=st.session_state.historias_csv,
                file_name="historias_usuario.csv",
                mime="text/csv"
            )
        else:
            st.info("Todavía no se ha generado el PRD.")

    # VISUALIZACIÓN DEL DOCUMENTO TÉCNICO

    with pestana_tecnica:
        if st.session_state.documento_tecnico_markdown is not None:
            if st.session_state.documento_tecnico_pendiente:
                st.warning("El documento técnico está pendiente de actualización.")

            st.markdown(st.session_state.documento_tecnico_markdown)

            st.download_button(
                label="Descargar documento técnico",
                data=st.session_state.documento_tecnico_markdown,
                file_name="docu_tech.md",
                mime="text/markdown"
            )

            with st.expander("Fuentes recuperadas del corpus"):
                for fuente in st.session_state.fuentes_recuperadas:
                    st.markdown(f"- {fuente}")
        else:
            st.info("Todavía no se ha generado el documento técnico.")
