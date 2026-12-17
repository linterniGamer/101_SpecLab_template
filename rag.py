"""Recuperación de documentación técnica desde ChromaDB."""

import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from config import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, SEARCH_K

def recuperar_documentos(consulta, api_key, k=SEARCH_K):
    # Comprobamos que existe la base de datos.
    if not CHROMA_DB_PATH.exists():
        raise ValueError("No existe la base de datos. Ejecuta primero indexador.py.")

    cliente = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

    # Comprobamos que existe la colección.
    coleccion = cliente.get_collection(name=COLLECTION_NAME)

    if coleccion.count() == 0:
        raise ValueError("La colección no contiene documentos.")

    # Configuramos el modelo de embeddings.
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key
    )

    # Cargamos la base de datos vectorial.
    base_datos = Chroma(
        client=cliente,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings
    )

    # Recuperamos los documentos más relevantes.
    documentos = base_datos.similarity_search(consulta, k=k)

    contexto = []
    fuentes = []

    # Obtenemos el contenido y la fuente de cada documento.
    for documento in documentos:
        fuente = documento.metadata["source"]

        contexto.append(f"Fuente: {fuente}\n\n{documento.page_content}")

        if fuente not in fuentes:
            fuentes.append(fuente)

    return str("\n\n".join(contexto)), fuentes