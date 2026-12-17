from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from prompts import CONVERSACION_PRODUCTO_PROMPT, CONVERSACION_TECNICA_PROMPT
from prompts import PRD_PROMPT, DOCUMENTO_TECNICO_PROMPT
from esquemas import PRD, DocumentoTecnico

from prompts import CONVERSACION_PRODUCTO_PROMPT, CONVERSACION_TECNICA_PROMPT


def responder_conversacion(mensaje: str, historial: list[BaseMessage], fase: str,
                            llm: ChatGoogleGenerativeAI) -> str:
    """Ejecuta la cadena de conversación adecuada para la fase controlada por Python."""
    prompt = CONVERSACION_PRODUCTO_PROMPT if fase == "producto" else CONVERSACION_TECNICA_PROMPT
    cadena = prompt | llm
    respuesta = cadena.invoke({"historial": historial, "mensaje": mensaje})
    return respuesta.text


def generar_prd(historial, llm):
    # Genera el documento de requisitos del producto.
    prompt = PRD_PROMPT
    cadena = prompt | llm.with_structured_output(PRD)
    respuesta = cadena.invoke({"historial": historial})

    return respuesta


def generar_documento_tecnico(prd_markdown, preferencias, contexto, llm):
    # Genera el documento técnico del producto.
    prompt = DOCUMENTO_TECNICO_PROMPT
    cadena = prompt | llm.with_structured_output(DocumentoTecnico)
    respuesta = cadena.invoke({"prd": prd_markdown, "preferencias": preferencias, "contexto": contexto})

    return respuesta