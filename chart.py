import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def suggest_chart(df: pd.DataFrame, user_question: str = "") -> go.Figure | None:
    """
    Heuristically picks the best chart type based on DataFrame content.
    Returns a Plotly Figure or None if no chart is suitable.
    """
    if df.empty:
        return None

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if not numeric_cols:
        return None

    date_cols = _detect_date_columns(df)
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()

    x_col = date_cols[0] if date_cols else (text_cols[0] if text_cols else df.columns[0])
    y_cols = numeric_cols

    # Time series → line chart
    if date_cols and len(y_cols) >= 1:
        if len(y_cols) == 1:
            fig = px.line(df, x=x_col, y=y_cols[0], markers=True,
                          title=f"{y_cols[0]} 趋势")
        else:
            fig = px.line(df, x=x_col, y=y_cols, markers=True,
                          title=f"多指标趋势")
        fig.update_layout(template="plotly_white", height=400)
        return fig

    # Small categorical → pie chart
    if text_cols and len(y_cols) == 1 and len(df) <= 8:
        fig = px.pie(df, names=text_cols[0], values=y_cols[0],
                     title=f"{y_cols[0]} 分布")
        fig.update_layout(template="plotly_white", height=400)
        return fig

    # Bar chart (grouped if multiple metrics)
    if text_cols and y_cols:
        if len(y_cols) == 1:
            fig = px.bar(df, x=x_col, y=y_cols[0],
                         title=f"{y_cols[0]} 统计")
        else:
            fig = px.bar(df, x=x_col, y=y_cols, barmode="group",
                         title="多指标对比")
        fig.update_layout(template="plotly_white", height=400)
        return fig

    # Two numeric columns → scatter
    if len(y_cols) == 2:
        fig = px.scatter(df, x=y_cols[0], y=y_cols[1],
                         title=f"{y_cols[0]} vs {y_cols[1]}")
        fig.update_layout(template="plotly_white", height=400)
        return fig

    # Fallback bar chart
    fig = px.bar(df, x=df.columns[0], y=y_cols[0],
                 title=f"{y_cols[0]} 统计")
    fig.update_layout(template="plotly_white", height=400)
    return fig


def _detect_date_columns(df: pd.DataFrame) -> list[str]:
    date_cols = []
    for col in df.select_dtypes(include=["datetime64", "datetime"]).columns:
        date_cols.append(col)
    for col in df.select_dtypes(include=["object"]).columns:
        sample = df[col].dropna().head(5)
        if len(sample) > 0:
            try:
                pd.to_datetime(sample)
                date_cols.append(col)
            except (ValueError, TypeError):
                pass
    return date_cols
