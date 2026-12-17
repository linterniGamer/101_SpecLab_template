
import os
import chromadb

from getpass import getpass
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from config import CORPUS_PATH, CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, BATCH_SIZE


def indexar():
    # 1. Obtenemos la clave del proveedor.
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()

    if not api_key:
        api_key = getpass("Introduce tu API key de Google (entrada oculta): ").strip()

    if not api_key:
        raise ValueError("La API key no puede estar vacía. No se ha modificado la base.")

    # 2. Cargamos un documento por Markdown, sin fragmentación.
    archivos = sorted(archivo for archivo in CORPUS_PATH.rglob("*")
                      if archivo.is_file() and archivo.suffix.lower() == ".md")

    if not archivos:
        raise ValueError(f"No hay documentos Markdown en {CORPUS_PATH}")

    documentos = []

    for archivo in archivos:
        loader = UnstructuredMarkdownLoader(str(archivo), mode="single")
        documentos_cargados = loader.load()

        for documento in documentos_cargados:
            documento.metadata = {"source": archivo.relative_to(CORPUS_PATH).as_posix()}
            documentos.append(documento)

        print(f"Documento cargado: {archivo.name}")

    # 3. Configuramos embeddings e indexamos en lotes.
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key
    )

    cliente = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

    # Borramos la colección en caso de que exista.
    for coleccion in cliente.list_collections():
        if coleccion.name == COLLECTION_NAME:
            cliente.delete_collection(name=COLLECTION_NAME)
            break

    # Creamos la colección.
    base_datos = Chroma(
        client=cliente,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings
    )

    # Indexamos los documentos por lotes.
    for i in range(0, len(documentos), BATCH_SIZE):
        lote = documentos[i:i + BATCH_SIZE]
        base_datos.add_documents(lote)

        print(f"Documentos indexados: {min(i + BATCH_SIZE, len(documentos))}/{len(documentos)}")

    # 4. Comprobamos y mostramos lo guardado en ChromaDB.
    coleccion = cliente.get_collection(name=COLLECTION_NAME)
    registros = coleccion.get(include=["metadatas"])

    print(f"\nColección: {COLLECTION_NAME}")
    print(f"Documentos almacenados: {coleccion.count()}")
    print("\nFuentes almacenadas:")

    for metadata in registros["metadatas"]:
        print(f"- {metadata['source']}")

    print("\nIndexación finalizada.")


if __name__ == "__main__":
    indexar()
