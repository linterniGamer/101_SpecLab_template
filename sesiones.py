"""Guardar y recuperar el estado de SpecLab sin llamar al modelo.

Este formato solo contiene datos del proyecto, nunca las credenciales de los
widgets ni el estado de ejecución interno de Streamlit.
"""
import json
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from esquemas import PRD, DocumentoTecnico
from exportadores import prd_a_markdown, documento_tecnico_a_markdown, historias_a_csv


MAX_ARCHIVO = 10 * 1024 * 1024  # 10 MiB


class MensajeSesion(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    rol: Literal["user", "assistant"]
    contenido: str
    fase: Literal["producto", "tecnica"]


class SesionSpecLab(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    formato: Literal["101_SpecLab"] = "101_SpecLab"
    version: Literal[1] = 1
    mensajes: list[MensajeSesion] = Field(min_length=1)
    fase: Literal["producto", "tecnica"]
    preferencias_tecnicas: list[str]
    prd: PRD | None = None
    documento_tecnico: DocumentoTecnico | None = None
    fuentes_recuperadas: list[str]
    documento_tecnico_pendiente: bool
    prd_pendiente: bool

    @model_validator(mode="after")
    def comprobar_coherencia(self):
        if self.prd is None and (self.fase == "tecnica" or self.prd_pendiente
                                 or self.documento_tecnico is not None):
            raise ValueError("La fase técnica y los documentos técnicos requieren un PRD.")
        if self.documento_tecnico is None and self.documento_tecnico_pendiente:
            raise ValueError("No hay documento técnico que actualizar.")
        return self


def guardar_sesion(estado):
    """Serializa únicamente los campos necesarios; no los widgets ni las claves."""
    sesion = SesionSpecLab(
        mensajes=estado["mensajes"],
        fase=estado["fase"],
        preferencias_tecnicas=estado["preferencias_tecnicas"],
        prd=estado["prd"],
        documento_tecnico=estado["documento_tecnico"],
        fuentes_recuperadas=estado["fuentes_recuperadas"],
        documento_tecnico_pendiente=estado["documento_tecnico_pendiente"],
        prd_pendiente=estado["prd_pendiente"],
    )
    return json.dumps(sesion.model_dump(mode="json"), ensure_ascii=False, indent=2)


def _leer_archivo(datos):
    if not datos or len(datos) > MAX_ARCHIVO:
        raise ValueError("El archivo está vacío o supera los 10 MB.")
    try:
        # Aceptamos UTF-8 y UTF-8 con BOM, incluyendo todos los acentos.
        return datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("El archivo debe estar en formato UTF-8.") from None


def _estado_desde_sesion(sesion):
    """Reconstruye todas las representaciones a partir de modelos validados."""
    prd = sesion.prd
    tecnico = sesion.documento_tecnico
    return {
        "mensajes": [m.model_dump() for m in sesion.mensajes],
        "fase": sesion.fase,
        "preferencias_tecnicas": list(sesion.preferencias_tecnicas),
        "prd": prd,
        "prd_markdown": prd_a_markdown(prd) if prd is not None else None,
        "historias_csv": historias_a_csv(prd) if prd is not None else None,
        "documento_tecnico": tecnico,
        "documento_tecnico_markdown": (
            documento_tecnico_a_markdown(tecnico) if tecnico is not None else None
        ),
        "fuentes_recuperadas": list(sesion.fuentes_recuperadas),
        "documento_tecnico_pendiente": sesion.documento_tecnico_pendiente,
        "prd_pendiente": sesion.prd_pendiente,
        "error": None,
        "mensaje_exito": None,
    }


def recuperar_sesion(datos):
    """Valida un JSON local antes de sustituir el estado de la sesión activa."""
    texto = _leer_archivo(datos)
    try:
        objeto = json.loads(texto)
        if (not isinstance(objeto, dict) or objeto.get("formato") != "101_SpecLab"
                or type(objeto.get("version")) is not int or objeto["version"] != 1):
            raise ValueError("El archivo no es una sesión compatible de 101_SpecLab (versión 1).")
        sesion = SesionSpecLab.model_validate(objeto)
    except json.JSONDecodeError:
        raise ValueError("El archivo JSON no es válido.") from None
    except ValidationError:
        raise ValueError("La estructura de la sesión no es válida o está incompleta.") from None
    return _estado_desde_sesion(sesion)


# El importador admite el formato exacto de prd_a_markdown (PRD.md).
# No usa un LLM, así que no inventa requisitos ni cambia identificadores.
_TITULO = "# Documento de requisitos del producto (PRD)"
_SECCIONES = [
    "## 1. Introducción",
    "## 2. Objetivos",
    "## 3. Casos de uso",
    "## 4. Historias de usuario",
]
_CABECERA_REGISTRO = re.compile(r"^### ([^\n]+?) - ([^\n]+)$", flags=re.MULTILINE)


def _separar_secciones(markdown):
    patron = r"^(" + "|".join(re.escape(s) for s in _SECCIONES) + r")[ \t]*$"
    coincidencias = list(re.finditer(patron, markdown, flags=re.MULTILINE))
    if [m.group(1) for m in coincidencias] != _SECCIONES:
        raise ValueError("El PRD no contiene los cuatro apartados de SpecLab en el orden esperado.")
    if markdown[:coincidencias[0].start()].strip() != _TITULO:
        raise ValueError("El archivo no tiene el título del PRD exportado por SpecLab.")
    return [
        markdown[m.end():coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(markdown)].strip()
        for i, m in enumerate(coincidencias)
    ]


def _lista(texto, campo):
    if not texto.strip():
        return []
    partes = re.split(r"(?m)^- ", texto.strip())
    if partes[0].strip() or len(partes) < 2:
        raise ValueError(f"No se reconoce la lista de {campo}.")
    valores = [parte.strip() for parte in partes[1:]]
    if any(not valor for valor in valores):
        raise ValueError(f"La lista de {campo} contiene un elemento vacío.")
    return valores


def _registros(texto, campo):
    if not texto.strip():
        return []
    coincidencias = list(_CABECERA_REGISTRO.finditer(texto))
    if not coincidencias or texto[:coincidencias[0].start()].strip():
        raise ValueError(f"No se reconocen los encabezados de {campo}.")
    return [
        (
            m.group(1).strip(),
            m.group(2).strip(),
            texto[m.end():coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)].strip(),
        )
        for i, m in enumerate(coincidencias)
    ]


def _campo_inicial(texto, etiqueta):
    prefijo = f"**{etiqueta}:** "
    if not texto.startswith(prefijo):
        raise ValueError(f"Falta el campo {etiqueta} en el PRD.")
    contenido = texto[len(prefijo):]
    # El exportador separa el campo y el texto siguiente mediante una línea en blanco.
    valor, separador, resto = contenido.partition("\n\n")
    if not separador or not valor.strip():
        raise ValueError(f"El campo {etiqueta} no tiene el formato esperado.")
    return valor.strip(), resto.strip()


def _normalizar_markdown(texto):
    return texto.replace("\r\n", "\n").replace("\r", "\n").strip()


def leer_prd_markdown(datos):
    """Recupera el PRD estructurado del Markdown generado anteriormente."""
    texto = _normalizar_markdown(_leer_archivo(datos))
    introduccion, objetivos, casos, historias = _separar_secciones(texto)
    casos_uso = []
    historias_usuario = []

    for identificador, nombre, cuerpo in _registros(casos, "casos de uso"):
        actor, descripcion = _campo_inicial(cuerpo, "Actor")
        casos_uso.append(
            {"identificador": identificador, "nombre": nombre,
             "actor": actor, "descripcion": descripcion}
        )

    for identificador, titulo, cuerpo in _registros(historias, "historias de usuario"):
        caso_uso, resto = _campo_inicial(cuerpo, "Caso de uso")
        partes = re.split(r"(?m)^\*\*Criterios de aceptación:\*\*[ \t]*$", resto)
        if len(partes) != 2:
            raise ValueError(f"No se reconocen los criterios de aceptación de {identificador}.")
        enunciado, criterios = partes
        historias_usuario.append(
            {"identificador": identificador, "titulo": titulo,
             "caso_uso_asociado": caso_uso, "enunciado": enunciado.strip(),
             "criterios_aceptacion": _lista(criterios, "criterios de aceptación")}
        )

    prd = PRD.model_validate({
        "introduccion": introduccion,
        "objetivos": _lista(objetivos, "objetivos"),
        "casos_uso": casos_uso,
        "historias_usuario": historias_usuario,
    })
    # Rechazamos archivos no compatibles en lugar de perder silenciosamente texto.
    # Comparamos también los saltos de línea, excepto los finales del documento.
    if _normalizar_markdown(prd_a_markdown(prd)) != texto:
        raise ValueError(
            "El Markdown no coincide con el formato exportado por SpecLab. "
            "Utiliza el PRD.md original o recupera una sesión JSON."
        )
    return prd


def importar_prd(datos):
    """Comienza en la fase técnica con el PRD importado como contexto previo."""
    prd = leer_prd_markdown(datos)
    markdown = prd_a_markdown(prd)
    sesion = SesionSpecLab(
        mensajes=[
            MensajeSesion(rol="user", fase="producto",
                          contenido="Este es el PRD ya acordado que quiero conservar:\n\n" + markdown),
            MensajeSesion(rol="assistant", fase="tecnica",
                          contenido="PRD importado correctamente. Podemos continuar con las tecnologías y restricciones técnicas."),
        ],
        fase="tecnica",
        preferencias_tecnicas=[],
        prd=prd,
        documento_tecnico=None,
        fuentes_recuperadas=[],
        documento_tecnico_pendiente=False,
        prd_pendiente=False,
    )
    return _estado_desde_sesion(sesion)
