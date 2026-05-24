import re

FORBIDDEN_PATTERNS = [
    (r"\bINSERT\b\s+(INTO\s+)?\w", "INSERT"),
    (r"\bUPDATE\b\s+\w", "UPDATE"),
    (r"\bDELETE\b\s+FROM", "DELETE"),
    (r"\bDROP\b\s+(TABLE|DATABASE|INDEX|VIEW)", "DROP"),
    (r"\bALTER\b\s+(TABLE|DATABASE|INDEX|VIEW)", "ALTER"),
    (r"\bCREATE\b\s+(TABLE|DATABASE|INDEX|VIEW)", "CREATE"),
    (r"\bTRUNCATE\b\s+(TABLE\s+)?\w", "TRUNCATE"),
    (r"\bRENAME\b\s+TABLE", "RENAME"),
    (r"\bREPLACE\b\s+INTO", "REPLACE"),
    (r"\bLOAD\b\s+DATA", "LOAD DATA"),
    (r"\bGRANT\b\s+\w+", "GRANT"),
    (r"\bREVOKE\b\s+\w+", "REVOKE"),
    (r"\bEXEC(UTE)?\b\s+\w", "EXEC/EXECUTE"),
    (r"\bCALL\b\s+\w", "CALL"),
    (r"\bINTO\s+(OUT|DUMP)FILE\b", "INTO OUTFILE/DUMPFILE"),
    (r"\bSLEEP\b\s*\(.*\)", "SLEEP"),
    (r"\bBENCHMARK\b\s*\(.*\)", "BENCHMARK"),
]


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Returns (is_safe, error_message).
    Only allows SELECT and WITH (CTE) queries.
    """
    sql_stripped = sql.strip()
    if not sql_stripped:
        return False, "SQL 语句为空"

    sql_upper = sql_stripped.upper()

    if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
        return False, "SQL 必须以 SELECT 或 WITH 开头，不允许其他操作"

    for pattern, label in FORBIDDEN_PATTERNS:
        if re.search(pattern, sql_upper):
            return False, f"禁止的关键字: {label}"

    if "FROM" not in sql_upper:
        return False, "SQL 必须包含 FROM 子句"

    return True, ""
