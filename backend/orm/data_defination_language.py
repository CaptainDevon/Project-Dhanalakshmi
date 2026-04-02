from sqlalchemy import MetaData , Table, Column, Integer, String , ForeignKey, PrimaryKeyConstraint
from backend.core.db import DatabaseEngine
from typing import List
from pydantic import BaseModel


metadata=MetaData()

class ColumnObject(BaseModel):
    name: str
    data_type: str
    data_size: int | None = None
    primary_key: bool = False
    foreign_key: str | None = None
    nullable: bool = True
    unique: bool = False


class TableBuilder:
    def __init__(self, engine):
        self.engine = engine
        self.metadata = MetaData()

    def create_table(self, table_name: str, columns: List[ColumnObject]):
        try:
            primary_keys = [col for col in columns if col.primary_key]
            if len(primary_keys) == 0:
                raise ValueError("At least one primary key is required")

            table_attributes = []

            for column in columns:
                column_type = self._get_column_type(column)

                kwargs = {
                    "primary_key": column.primary_key,
                    "nullable": column.nullable,
                    "unique": column.unique
                }

                if column.foreign_key:
                    attribute = Column(
                        column.name,
                        column_type,
                        ForeignKey(column.foreign_key),
                        **kwargs
                    )
                else:
                    attribute = Column(
                        column.name,
                        column_type,
                        **kwargs
                    )

                table_attributes.append(attribute)

            table = Table(table_name, self.metadata, *table_attributes)
            self.metadata.create_all(self.engine)

            return {
                'status': 'success',
                'message': 'Table Creation Successful',
                'result': str(table)
            }

        except Exception as e:
            return {
                'status': 'failure',
                'message': 'Table Creation failed',
                'reason': str(e)
            }

    def _get_column_type(self, column: ColumnObject):
        if column.data_type == "int":
            return Integer()
        elif column.data_type == "string":
            size = column.data_size if column.data_size is not None else 255
            return String(size)
        else:
            raise ValueError(f"Unsupported type: {column.data_type}")
        

if __name__=="__main__":
    table1="USER"
    user_columns = [
        ColumnObject(
            name="id",
            data_type="int",
            primary_key=True,
            nullable=False
        ),
        ColumnObject(
            name="username",
            data_type="string",
            data_size=100,
            nullable=False,
            unique=True
        ),
        ColumnObject(
            name="email",
            data_type="string",
            data_size=150,
            nullable=False,
            unique=True
        )
    ]

    table2="ORDERS"
    orders_columns = [
        ColumnObject(
            name="order_id",
            data_type="int",
            primary_key=True,
            nullable=False
        ),
        ColumnObject(
            name="user_id",
            data_type="int",
            foreign_key="USER.id", 
            nullable=False
        ),
        ColumnObject(
            name="product_name",
            data_type="string",
            data_size=200,
            nullable=False
        )
    ]

    db_engine=DatabaseEngine()
    table_builder=TableBuilder(db_engine.get_engine())

    print(f"Creating {table1} table")
    table_builder.create_table(table1,user_columns)
    print(f"Creating {table2} table")
    table_builder.create_table(table2,orders_columns)





