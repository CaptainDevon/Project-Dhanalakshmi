from pydantic import BaseModel

class ColumnObject(BaseModel):
    name: str
    data_type: str
    data_size: int | None = None
    primary_key: bool = False
    foreign_key: str | None = None
    nullable: bool = True
    unique: bool = False