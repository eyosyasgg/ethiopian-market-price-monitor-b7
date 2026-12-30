from psycopg.errors import InsufficientPrivilege


def denied(conn, statement):
    try:
        with conn.transaction():
            conn.execute(statement)
    except InsufficientPrivilege:
        return
    raise AssertionError(f"expected access denial for {statement}")
