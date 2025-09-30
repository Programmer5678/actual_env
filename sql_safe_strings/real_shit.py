# # from psycopg import sql
# # from collections.abc import Iterable
# # from decimal import Decimal
# # from datetime import date, time, datetime
# # from uuid import UUID

# # def _is_primitive(val):
# #     return isinstance(
# #         val,
# #         (
# #             str, bytes, bytearray,
# #             int, float, complex, bool, type(None),
# #             Decimal, date, time, datetime, UUID
# #         )
# #     )


# # def sql_map(obj, func):
# #     """
# #     Recursively walk a psycopg.sql composable and apply `func` to the
# #     *primitive contents* of Identifiers, Literals, Placeholders, and SQL.
# #     If obj is a primitive, return func(obj) directly.
# #     """
# #     # Dive into Composed
# #     if isinstance(obj, sql.Composed):
# #         return sql.Composed([sql_map(part, func) for part in obj])

# #     # Identifier -> run func on its .string
# #     if isinstance(obj, sql.Identifier):
# #         return sql.Identifier(func(obj.string))

# #     # Literal -> run func on the wrapped Python object
# #     if isinstance(obj, sql.Literal):
# #         val = obj._wrapped
# #         if not _is_primitive(val):
# #             raise TypeError(f"Unsupported type inside Literal: {type(val).__name__}")
# #         return sql.Literal(func(val))

# #     # Placeholder -> run func on its name
# #     if isinstance(obj, sql.Placeholder):
# #         return sql.Placeholder(func(obj.name))

# #     # Raw SQL fragment -> run func on its string
# #     if isinstance(obj, sql.SQL):
# #         return obj
# #         return sql.SQL(func(obj.string))

# #     # Container types: only allow list/tuple
# #     if isinstance(obj, Iterable) and not isinstance(obj, (str, bytes, bytearray)):
# #         if isinstance(obj, tuple):
# #             return tuple(sql_map(item, func) for item in obj)
# #         if isinstance(obj, list):
# #             return [sql_map(item, func) for item in obj]
# #         raise TypeError(f"Unsupported iterable type {type(obj).__name__} in sql_map")

# #     # Plain primitive
# #     if _is_primitive(obj):
# #         return func(obj)

# #     raise TypeError(f"Unsupported type in sql_map: {type(obj).__name__}")

# # query = sql.SQL("SELECT * FROM {table} WHERE id = {id}").format(table=sql.Identifier('55'), id=sql.Literal(1))   # type: ignore
# # print(query)
# # print( sql_map(query, lambda x : x ) )

# # q = sql.SQL("select * from {iden}", iden="iden")
# # print( q )
# # print( q. )
# from psycopg import sql
# q = sql.Identifier("iden\"withquote")
# print(q.as_string( None ) )
# print(str(q.as_bytes( None ))) 