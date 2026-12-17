"""Exportaciones deterministas desde datos validados: no requieren un LLM."""

import csv
import io

'''Convertidor de prd a texto markdown''' 
def prd_a_markdown(prd):
    # Convierte un PRD validado en Markdown.
    lineas = [
        f"# Documento de requisitos del producto (PRD)\n\n" +
        f"## 1. Introducción\n\n{prd.introduccion}\n\n" +
        f"## 2. Objetivos\n"
    ]

    for objetivo in prd.objetivos:
        lineas.append(f"- {objetivo}")

    lineas.extend(["", "## 3. Casos de uso", ""])

    for caso in prd.casos_uso:
        lineas.append(f"### {caso.identificador} - {caso.nombre}\n\n**Actor:** {caso.actor}\n\n{caso.descripcion}\n")

    lineas.extend(["## 4. Historias de usuario", ""])

    for historia in prd.historias_usuario:
        lineas.append(f"### {historia.identificador} - {historia.titulo}\n\n**Caso de uso:** {historia.caso_uso_asociado}\n\n{historia.enunciado}\n\n**Criterios de aceptación:**\n")

        for criterio in historia.criterios_aceptacion:
            lineas.append(f"- {criterio}")

        lineas.append("")

    return str("\n".join(lineas))


'''Convertidor de documento técnico a texto markdown''' 
def documento_tecnico_a_markdown(documento):
    # Convierte un documento técnico en Markdown.
    lineas = [
        f"# Documento técnico\n\n" +
        f"## 1. Contexto y restricciones\n\n{documento.contexto_restricciones}\n\n" +
        f"## 2. Tecnologías seleccionadas\n"
    ]

    for tecnologia in documento.tecnologias:
        lineas.append(f"### {tecnologia.nombre}\n\n**Función:** {tecnologia.funcion}\n\n**Justificación:** {tecnologia.justificacion}\n\n**Estado:** {tecnologia.estado}\n")

    lineas.extend([
        "## 3. Organización e integración\n",
        f"{documento.organizacion_integracion}\n",
        "## 4. Reglas de desarrollo\n"
    ])

    for regla in documento.reglas_desarrollo:
        lineas.append(f"- {regla}")

    lineas.extend(["", "## 5. Fuentes técnicas", ""])

    for fuente in documento.fuentes:
        lineas.append(f"- **{fuente.fuente}:** {fuente.uso}")

    lineas.extend(["", "## 6. Decisiones pendientes", ""])

    for decision in documento.decisiones_pendientes:
        lineas.append(f"- {decision}")

    return str("\n".join(lineas))


'''Exportar historias a csv''' 
def historias_a_csv(prd):
    # Exporta las historias de usuario a CSV para Jira.
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida)

    escritor.writerow(["Issue Type", "Summary", "Description"])

    for historia in prd.historias_usuario:
        criterios = []

        for criterio in historia.criterios_aceptacion:
            criterios.append(f"- {criterio}")

        descripcion = (
            f"Caso de uso: {historia.caso_uso_asociado}\n\n" +
            f"{historia.enunciado}\n\n" +
            f"Criterios de aceptación:\n" +
            "\n".join(criterios)
        )

        escritor.writerow([
            "Story",
            f"{historia.identificador} - {historia.titulo}",
            descripcion
        ])

    return str(salida.getvalue())