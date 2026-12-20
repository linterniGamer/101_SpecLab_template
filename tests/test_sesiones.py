"""Pruebas offline: sin Streamlit, Gemini, ChromaDB ni API Key."""
import csv
import io
import json
import unittest

from esquemas import PRD, DocumentoTecnico
from exportadores import prd_a_markdown, documento_tecnico_a_markdown, historias_a_csv
from sesiones import guardar_sesion, recuperar_sesion, importar_prd, leer_prd_markdown


def ejemplo():
    return PRD.model_validate({
        "introduccion": "Aplicación de mensajería para pequeños grupos de amigos.\n\n"
                        "Permite conversar en español y gestionar chats privados.",
        "objetivos": ["Enviar mensajes en tiempo real.", "Conservar el historial."],
        "casos_uso": [
            {"identificador": "CU-01", "nombre": "Enviar un mensaje",
             "actor": "Usuario registrado", "descripcion": "El usuario escribe y envía un mensaje."},
            {"identificador": "CU-02", "nombre": "Crear grupo",
             "actor": "Usuario", "descripcion": "Se crea un grupo.\n\nSe añaden amigos."},
        ],
        "historias_usuario": [
            {"identificador": "HU-01", "titulo": "Envío - mensajes",
             "caso_uso_asociado": "CU-01",
             "enunciado": "Como usuario, quiero enviar mensajes para hablar con mis amigos.",
             "criterios_aceptacion": ["El receptor ve el mensaje.", "Se conservan tildes y ñ."]},
            {"identificador": "HU-02", "titulo": "Crear grupo",
             "caso_uso_asociado": "CU-02",
             "enunciado": "Como usuario quiero crear un grupo para mis amigos.",
             "criterios_aceptacion": ["Hasta 20 personas.", "Los miembros pueden conversar."]},
        ]
    })


def tecnico():
    return DocumentoTecnico.model_validate({
        "contexto_restricciones": "Aplicación web sencilla.",
        "tecnologias": [{"nombre": "Python", "funcion": "Backend",
                         "justificacion": "Preferencia del usuario.", "estado": "Confirmada"}],
        "organizacion_integracion": "API web.",
        "reglas_desarrollo": ["Validar entradas."],
        "fuentes": [{"fuente": "python.md", "uso": "Backend"}],
        "decisiones_pendientes": ["Despliegue definitivo."],
    })


def estado(prd=None, doc=None):
    return {
        "mensajes": [
            {"rol": "user", "fase": "producto", "contenido": "Quiero una app de mensajería."},
            {"rol": "assistant", "fase": "producto", "contenido": "¿Para quién?"},
            {"rol": "user", "fase": "tecnica" if prd else "producto", "contenido": "Para pequeños grupos."},
        ],
        "fase": "tecnica" if prd else "producto",
        "preferencias_tecnicas": ["Python"] if prd else [],
        "prd": prd,
        "documento_tecnico": doc,
        "fuentes_recuperadas": ["python.md"] if doc else [],
        "documento_tecnico_pendiente": bool(doc),
        "prd_pendiente": False,
        "api_key": "NO_EXPORTAR_NUNCA_ESTA_CLAVE",
        "API Key de Google": "TAMPOCO_EXPORTAR_ESTA_CLAVE",
        "error": "secreto del error",
    }


class PruebasSesiones(unittest.TestCase):
    def test_roundtrip_prd(self):
        prd = ejemplo()
        markdown = prd_a_markdown(prd)
        recuperado = leer_prd_markdown(markdown.encode("utf-8"))
        self.assertEqual(recuperado, prd)

    def test_prd_bom_crlf(self):
        prd = ejemplo()
        datos = ("\ufeff" + prd_a_markdown(prd).replace("\n", "\r\n")).encode("utf-8")
        self.assertEqual(leer_prd_markdown(datos), prd)

    def test_importar_prd_sin_consultar_modelo(self):
        prd = ejemplo()
        restaurado = importar_prd(prd_a_markdown(prd).encode())
        self.assertEqual(restaurado["fase"], "tecnica")
        self.assertEqual(restaurado["prd"], prd)
        self.assertEqual(restaurado["prd_markdown"], prd_a_markdown(prd))
        self.assertEqual(restaurado["historias_csv"], historias_a_csv(prd))
        self.assertIsNone(restaurado["documento_tecnico"])
        self.assertIn("HU-02", restaurado["mensajes"][0]["contenido"])
        filas = list(csv.DictReader(io.StringIO(restaurado["historias_csv"])))
        self.assertEqual(len(filas), 2)
        self.assertIn("CU-02", filas[1]["Description"])
        self.assertIn("Se conservan tildes y ñ.", filas[0]["Description"])

    def test_sesion_completa(self):
        actual = estado(ejemplo(), tecnico())
        exportada = guardar_sesion(actual)
        self.assertNotIn("NO_EXPORTAR", exportada)
        self.assertNotIn("TAMPOCO_EXPORTAR", exportada)
        self.assertNotIn("secreto del error", exportada)
        restaurada = recuperar_sesion(exportada.encode())
        for clave in ("mensajes", "fase", "preferencias_tecnicas", "prd",
                      "documento_tecnico", "fuentes_recuperadas",
                      "documento_tecnico_pendiente", "prd_pendiente"):
            self.assertEqual(restaurada[clave], actual[clave])
        self.assertEqual(restaurada["prd_markdown"], prd_a_markdown(actual["prd"]))
        self.assertEqual(restaurada["documento_tecnico_markdown"],
                         documento_tecnico_a_markdown(actual["documento_tecnico"]))
        self.assertEqual(restaurada["historias_csv"], historias_a_csv(actual["prd"]))
        self.assertNotIn("api_key", restaurada)

    def test_sesion_sin_documentos(self):
        actual = estado()
        restaurada = recuperar_sesion(guardar_sesion(actual).encode())
        self.assertEqual(restaurada["mensajes"], actual["mensajes"])
        self.assertEqual(restaurada["fase"], "producto")
        self.assertIsNone(restaurada["prd_markdown"])
        self.assertIsNone(restaurada["historias_csv"])

    def test_prd_pendiente(self):
        actual = estado(ejemplo(), tecnico())
        actual["fase"] = "producto"
        actual["prd_pendiente"] = True
        restaurada = recuperar_sesion(guardar_sesion(actual).encode())
        self.assertEqual(restaurada["fase"], "producto")
        self.assertTrue(restaurada["prd_pendiente"])
        self.assertTrue(restaurada["documento_tecnico_pendiente"])

    def test_json_invalido(self):
        for datos in (b"", b"{", b'{"version": 1}', b"\xff", b"[]"):
            with self.subTest(datos=datos):
                with self.assertRaises(ValueError):
                    recuperar_sesion(datos)

    def test_version_incompatible(self):
        obj = json.loads(guardar_sesion(estado()))
        obj["version"] = 2
        with self.assertRaises(ValueError):
            recuperar_sesion(json.dumps(obj).encode())

    def test_estado_incoherente(self):
        obj = json.loads(guardar_sesion(estado()))
        obj["fase"] = "tecnica"
        with self.assertRaises(ValueError):
            recuperar_sesion(json.dumps(obj).encode())

    def test_rechazar_markdown_ajeno_o_alterado(self):
        for datos in (b"# Otro documento", b"Esto no es un PRD",
                      prd_a_markdown(ejemplo()).replace("**Actor:**", "**Autor:**").encode()):
            with self.subTest(datos=datos):
                with self.assertRaises(ValueError):
                    importar_prd(datos)

    def test_prd_vacio_bloques(self):
        prd = PRD(introduccion="Idea.", objetivos=[], casos_uso=[], historias_usuario=[])
        self.assertEqual(leer_prd_markdown(prd_a_markdown(prd).encode()), prd)

    def test_recuperar_sesion_importada(self):
        prd = ejemplo()
        restaurado = importar_prd(prd_a_markdown(prd).encode())
        reimportado = recuperar_sesion(guardar_sesion(restaurado).encode())
        self.assertEqual(restaurado, reimportado)


if __name__ == "__main__":
    unittest.main()
