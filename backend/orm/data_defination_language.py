from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import MetaData , Table, Column, Integer, String , Float, Boolean, ForeignKey, inspect, delete
from backend.core.db import DatabaseEngine
from typing import List
from backend.testing.orm_testing.ddl_testing.ddl_testing1 import alter_user_table, rename_and_cleanup, setup_tables
from backend.utils.schema import ColumnObject

metadata=MetaData()

class TableBuilder:

    # Constructor
    def __init__(self, engine):
        self.engine = engine
        self.metadata = MetaData()

    # Public methods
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
        
    def delete_table(self,table_name:str):
        try:
            table = Table(table_name, self.metadata, autoload_with=self.engine)
            with self.engine.begin() as conn:
                table.drop(conn)

            return {
                'status': 'success',
                'message': 'Table Deletion Successful'
            }
        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The table deletion failed',
                'reason': str(e)
            } 
        
    def truncate_table(self,table_name:str):
        try:
            with self.engine.begin() as conn:
                conn.execute(delete(Table(table_name,self.metadata,autoload_with=conn)))

            return {
                'status':'success',
                'message':f'{table_name} truncated'
            }
        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The table truncation failed',
                'reason': str(e)
            } 

    def alter_table_add_column(self, table_name: str, columns):
        try:
            existing_columns = self._get_columns_from_table(table_name)

            results = []

            with self.engine.begin() as conn:
                ctx = MigrationContext.configure(conn)
                op = Operations(ctx)

                for column in columns:
                    column_type = self._get_column_type(column)

                    if column.name in existing_columns:
                        results.append({
                            'column': column.name,
                            'status': 'skipped'
                        })
                        continue

                    op.add_column(
                        table_name,
                        Column(column.name, column_type)
                    )

                    results.append({
                        'column': column.name,
                        'status': 'added',
                        'datatype': str(column_type)
                    })

            return {
                'status': 'completed',
                'details': results
            }

        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The operation failed',
                'reason': str(e)
            }


    def alter_table_drop_column(self,table_name:str,column_names:List[str]):
        try:
            existing_columns = self._get_columns_from_table(table_name)

            results = []

            with self.engine.begin() as conn:
                ctx = MigrationContext.configure(conn)
                op = Operations(ctx)

                for name in column_names:
                    if name not in existing_columns:
                        results.append({
                            'column':name,
                            'status':'skipped',
                            'message':f'{table_name}: The Column {name} doesnt exist'
                        })
                        continue
                    
                    op.drop_column(table_name,name)

                    results.append({
                        'column':name,
                        'status':'removed',
                        'message':f'{table_name}: The Column {name} removed'
                    })

            return {
                'status': 'completed',
                'details': results
            }



        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The operation failed',
                'reason': str(e)
            }
        
    def alter_table_modify_table(self,old_table_name:str,new_table_name:str):
        try:
            with self.engine.begin() as conn:
                ctx = MigrationContext.configure(conn)
                op = Operations(ctx)

                op.rename_table(old_table_name,new_table_name)
            return{
                'status':'success',
                'message':f'table {old_table_name} changed to {new_table_name}'
            }
        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The operation failed',
                'reason': str(e)
            }
            

    def alter_table_modify_column(self,table_name:str,columns:List[ColumnObject]):
        try:
            existing_columns = self._get_columns_from_table(table_name)
            results=[]

            with self.engine.begin() as conn:
                ctx = MigrationContext.configure(conn)
                op = Operations(ctx)

                for column in columns:
                    if column.name not in existing_columns:
                        results.append({
                            'column':column.name,
                            'status':'skipped',
                            'message':f'{table_name}: The Column {column.name} doesnt exist'
                        })
                        continue
                    
                    kwargs = self._column_to_alter_kwargs(column)
                    op.alter_column(
                        table_name,
                        column.name,
                        **kwargs
                    )

                    results.append({
                        'column':column.name,
                        'status':'modified',
                        'message':f'{table_name}: The Column {column.name} modified',
                        'datatype':column.data_type,
                        'datasize':column.data_size
                    })

            return {
                'status': 'completed',
                'details': results
            }
        
        except Exception as e:
            return {
                'status': 'failure',
                'message': 'The operation failed',
                'reason': str(e)
            }




    
    # Private methods
    def _get_column_type(self, column: ColumnObject):
        type_map = {
            "int": Integer,
            "float": Float,
            "bool": Boolean,
        }

        if column.data_type == "string":
            size = column.data_size if column.data_size is not None else 255
            return String(size)

        if column.data_type in type_map:
            return type_map[column.data_type]()

        raise ValueError(f"Unsupported type: {column.data_type}")
    
    def _get_columns_from_table(self,table_name):
        inspection=inspect(self.engine)
        return {col["name"] for col in inspection.get_columns(table_name)}
    
    def _column_to_alter_kwargs(self, column: ColumnObject):
        kwargs = {}

        if column.data_type:
            col_type = self._get_column_type(column)
            kwargs["type_"] = col_type
            kwargs["existing_type"] = col_type

        if column.nullable is not None:
            kwargs["nullable"] = column.nullable
            kwargs["existing_nullable"] = not column.nullable

        return kwargs
    
        

if __name__ == "__main__":
    db_engine = DatabaseEngine()
    engine = db_engine.get_engine()

    table_builder = TableBuilder(engine)

    table1, table2 = setup_tables(table_builder)
    alter_user_table(table_builder, table1)
    rename_and_cleanup(table_builder, table1, table2)