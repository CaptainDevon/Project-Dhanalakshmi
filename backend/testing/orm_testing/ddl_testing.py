from backend.utils.schema import ColumnObject

def setup_tables(table_builder):
    table1 = "USER"
    table2 = "ORDERS"

    user_columns = [
        ColumnObject(name="id", data_type="int", primary_key=True, nullable=False),
        ColumnObject(name="username", data_type="string", data_size=100, nullable=False, unique=True),
        ColumnObject(name="email", data_type="string", data_size=150, nullable=False, unique=True)
    ]

    orders_columns = [
        ColumnObject(name="order_id", data_type="int", primary_key=True, nullable=False),
        ColumnObject(name="user_id", data_type="int", foreign_key="USER.id", nullable=False),
        ColumnObject(name="product_name", data_type="string", data_size=200, nullable=False)
    ]

    print("Creating USER table")
    print(table_builder.create_table(table1, user_columns))

    print("Creating ORDERS table")
    print(table_builder.create_table(table2, orders_columns))

    return table1, table2


def alter_user_table(table_builder, table1):
    new_columns = [
        ColumnObject(name="age", data_type="int", nullable=True),
        ColumnObject(name="phone", data_type="string", data_size=15, nullable=True),
        ColumnObject(name="wife_name", data_type="string", data_size=150),
        ColumnObject(name="martial_status", data_type="bool")
    ]

    print("Adding columns")
    print(table_builder.alter_table_add_column(table1, new_columns))

    remove_columns = ["wife_name", "martial_status", "hometown"]

    print("Dropping columns")
    print(table_builder.alter_table_drop_column(table1, remove_columns))

    alter_columns = [
        ColumnObject(name="username", data_type="string", data_size=20, nullable=False),
        ColumnObject(name="password", data_type="string", data_size=255, nullable=False),
        ColumnObject(name="email", data_type="string", nullable=False)
    ]

    print("Modifying columns")
    print(table_builder.alter_table_modify_column(table1, alter_columns))


def rename_and_cleanup(table_builder, table1, table2):
    new_name = "users"

    print("Renaming table")
    print(table_builder.alter_table_modify_table(table1, new_name))

    print("Deleting all rows from ORDERS")
    print(table_builder.delete_table(table2))