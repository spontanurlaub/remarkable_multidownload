from enum import Enum
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class DocumentType(Enum):
    CollectionType = "CollectionType"
    DocumentType = "DocumentType"


class Orientation(Enum):
    portrait = "portrait"
    landscape = "landscape"


class Tag(BaseModel):
    name: str
    timestamp: int


class BaseDocument(BaseModel):
    Bookmarked: bool
    ID: str
    ModifiedClient: datetime
    Parent: str
    Type: str
    VissibleName: str
    tags: Optional[List[Tag]] = []


class CollectionDocument(BaseDocument):
    pass


class FileDocument(BaseDocument):
    fileType: str
