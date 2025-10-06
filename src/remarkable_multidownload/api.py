from remarkable_multidownload.model import CollectionDocument, FileDocument
import requests
from typing import Optional, List, Union
from io import BytesIO
import json  # Ensure we can decode JSON from raw bytes with UTF-8

BASE_URL = "http://10.11.99.1"

def get_documents(
    parent: Optional[str] = None,
) -> List[Union[CollectionDocument, FileDocument]]:
    url = f"{BASE_URL}/documents/{parent if parent else ''}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    documents = json.loads(response.content.decode("utf-8"))
    return [
        (
            FileDocument.model_validate(doc)
            if doc["Type"] == "DocumentType"
            else CollectionDocument.model_validate(doc)
        )
        for doc in documents
    ]

def collect_file_ids(
    parent: Optional[str] = None,
    directory_prefix: Optional[str] = None,
) -> dict[str, str]:
    if directory_prefix is None:
        directory_prefix = ""
    documents = get_documents(parent)
    file_ids = {}
    for doc in documents:
        if isinstance(doc, FileDocument):
            file_path = f"{directory_prefix}{doc.VissibleName}.pdf"
            file_ids[file_path] = doc.ID
        elif isinstance(doc, CollectionDocument):
            sub_prefix = f"{directory_prefix}{doc.VissibleName}/"
            file_ids.update(collect_file_ids(doc.ID, sub_prefix))
    return file_ids

def download_document_as_pdf(document_id: str) -> BytesIO:
    url = f"{BASE_URL}/download/{document_id}/placeholder"
    response = requests.get(url, timeout=50)
    response.raise_for_status()
    return BytesIO(response.content)

def find_id_by_path(path: str) -> Optional[str]:
    parts = path.strip("/").split("/")
    current_parent = None
    for part in parts:
        documents = get_documents(current_parent)
        matching_docs = [doc for doc in documents if doc.VissibleName == part]
        if not matching_docs:
            raise ValueError(f"Path segment '{part}' not found.")
        current_parent = matching_docs[0].ID
    return current_parent