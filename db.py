import re
import pymysql
import pandas as pd
import numpy as np
from config import (
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE,
    QUERY_TIMEOUT_SECONDS,
)


def get_connection():
    return pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        charset="utf8mb4",
        read_timeout=QUERY_TIMEOUT_SECONDS,
        connect_timeout=10,
        cursorclass=pymysql.cursors.DictCursor,
    )


def extract_schema() -> str:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            tables = [row[list(row.keys())[0]] for row in cur.fetchall()]

        full_create_sqls = {}
        for table_name in tables:
            with conn.cursor() as cur:
                cur.execute(f"SHOW CREATE TABLE `{table_name}`")
                row = cur.fetchone()
                full_create_sqls[table_name] = row["Create Table"]

        # Build table definitions
        schema_parts = []
        for table_name in tables:
            parsed = _parse_create_table(full_create_sqls[table_name])
            schema_parts.append(f"## {table_name}\n{parsed}")

        # Add relationship summary
        relationships = _extract_relationships(full_create_sqls)
        if relationships:
            schema_parts.append("## 表关联关系\n" + relationships)

        return "\n\n".join(schema_parts)
    finally:
        conn.close()


def execute_query(sql: str) -> pd.DataFrame:
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            if rows:
                columns = [d[0] for d in cur.description]
                return pd.DataFrame(rows, columns=columns)
            return pd.DataFrame()
    finally:
        conn.close()


def _parse_create_table(create_sql: str) -> str:
    """Extract column definitions, PK, and FK from CREATE TABLE, stripping ENGINE/CHARSET noise."""
    match = re.search(
        r"CREATE TABLE.*?\((.*)\)\s*ENGINE=", create_sql, re.DOTALL
    )
    if not match:
        match = re.search(
            r"CREATE TABLE.*?\((.*)\)\s*;", create_sql, re.DOTALL
        )
    if match:
        body = match.group(1).strip()
        columns = []
        constraints = []
        for line in body.split("\n"):
            stripped = line.strip().rstrip(",")
            if not stripped:
                continue
            if any(stripped.upper().startswith(kw) for kw in
                   ["PRIMARY KEY", "UNIQUE KEY", "KEY ", "INDEX ", "CONSTRAINT", "FOREIGN KEY"]):
                constraints.append(stripped)
            else:
                columns.append(stripped)
        result = "\n".join(columns)
        if constraints:
            result += "\n" + "\n".join(constraints)
        return result
    return create_sql


def _extract_relationships(create_sqls: dict) -> str:
    """Extract foreign key relationships from all CREATE TABLE statements
    and return a human-readable relationship summary."""
    lines = []
    for table_name, create_sql in create_sqls.items():
        for m in re.finditer(
            r"CONSTRAINT\s+\S+\s+FOREIGN KEY\s*\(`?(\w+)`?\)\s*REFERENCES\s*`?(\w+)`?\s*\(`?(\w+)`?\)",
            create_sql, re.IGNORECASE
        ):
            fk_col = m.group(1)
            ref_table = m.group(2)
            ref_col = m.group(3)
            lines.append(
                f"- `{table_name}`.{fk_col} -> `{ref_table}`.{ref_col} "
                f"(JOIN: `{table_name}` JOIN `{ref_table}` ON `{table_name}`.`{fk_col}` = `{ref_table}`.`{ref_col}`)"
            )
    return "\n".join(lines) if lines else ""


def drop_table(table_name: str):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(f"DROP TABLE IF EXISTS `{table_name}`")
        conn.commit()
    finally:
        conn.close()


def upload_dataframe(df: pd.DataFrame, table_name: str, mode: str = "replace"):
    """
    Upload a pandas DataFrame to MySQL as a new table.
    Args:
        df: DataFrame to upload
        table_name: target table name
        mode: 'replace' = drop and recreate, 'append' = insert into existing table
    """
    # Clean column names: remove special chars, replace spaces with underscore
    df.columns = [
        re.sub(r"[^\w一-鿿]", "_", str(c)).strip("_") or f"col_{i}"
        for i, c in enumerate(df.columns)
    ]

    type_map = _infer_column_types(df)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if mode == "replace":
                cur.execute(f"DROP TABLE IF EXISTS `{table_name}`")

                col_defs = ["`id` INT AUTO_INCREMENT PRIMARY KEY"]
                for col_name, col_type in type_map.items():
                    safe_name = f"`{col_name}`"
                    col_defs.append(f"{safe_name} {col_type}")

                create_sql = (
                    f"CREATE TABLE `{table_name}` (\n  "
                    + ",\n  ".join(col_defs)
                    + f"\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
                )
                cur.execute(create_sql)

            # INSERT data (skip the auto-increment id column)
            columns = [f"`{c}`" for c in type_map.keys()]
            placeholders = ", ".join(["%s"] * len(columns))
            insert_sql = (
                f"INSERT INTO `{table_name}` ({', '.join(columns)}) "
                f"VALUES ({placeholders})"
            )

            # Batch insert: replace NaN with None, convert numpy types to native Python
            batch_size = 1000
            rows = []
            for _, row in df.iterrows():
                values = []
                for col in type_map.keys():
                    val = row[col]
                    if pd.isna(val):
                        values.append(None)
                    elif isinstance(val, (bool, np.bool_)):
                        values.append(int(val))
                    elif isinstance(val, (int, np.integer)):
                        values.append(int(val))
                    elif isinstance(val, (float, np.floating)):
                        values.append(float(val))
                    elif isinstance(val, (pd.Timestamp,)):
                        values.append(val.to_pydatetime().strftime("%Y-%m-%d %H:%M:%S"))
                    else:
                        values.append(str(val))
                rows.append(tuple(values))

                if len(rows) >= batch_size:
                    cur.executemany(insert_sql, rows)
                    rows = []

            if rows:
                cur.executemany(insert_sql, rows)

            conn.commit()
            return len(df)
    finally:
        conn.close()


def _infer_column_types(df: pd.DataFrame) -> dict[str, str]:
    """Infer MySQL column types from DataFrame column data."""
    type_map = {}
    for col in df.columns:
        sample = df[col].dropna()
        if len(sample) == 0:
            type_map[col] = "VARCHAR(255)"
            continue

        # Check datetime64 first
        if pd.api.types.is_datetime64_any_dtype(sample):
            type_map[col] = "DATETIME"
            continue

        # Integer
        if pd.api.types.is_integer_dtype(sample):
            max_val = int(sample.abs().max())
            min_val = int(sample.min())
            if min_val >= 0 and max_val <= 255:
                type_map[col] = "TINYINT UNSIGNED"
            elif min_val >= -32768 and max_val <= 32767:
                type_map[col] = "SMALLINT"
            elif min_val >= -2147483648 and max_val <= 2147483647:
                type_map[col] = "INT"
            else:
                type_map[col] = "BIGINT"
            continue

        # Float
        if pd.api.types.is_float_dtype(sample):
            type_map[col] = "DECIMAL(18,4)"
            continue

        # Boolean
        if pd.api.types.is_bool_dtype(sample):
            type_map[col] = "TINYINT(1)"
            continue

        # For object/string columns, try datetime first
        try:
            pd.to_datetime(sample.head(20))
            type_map[col] = "DATETIME"
            continue
        except (ValueError, TypeError):
            pass

        # String: calculate max length
        str_sample = sample.astype(str)
        max_len = int(str_sample.str.len().max()) if len(str_sample) > 0 else 255
        max_len = max(max_len * 2, 50)
        max_len = min(max_len, 2000)
        type_map[col] = f"VARCHAR({max_len})"

    return type_map
