import streamlit as st
import pandas as pd
from db import extract_schema, execute_query, upload_dataframe, drop_table
from llm import generate_sql, analyze_results
from safety import validate_sql
from chart import suggest_chart
from config import MAX_RESULT_ROWS

st.set_page_config(page_title="AI 数据分析助手", page_icon="📊", layout="wide")
st.title("📊 AI 数据分析助手")
st.caption("用中文描述你的需求，AI 自动生成 SQL、执行查询、可视化并分析结果")

# ---- Session State ----
if "messages" not in st.session_state:
    st.session_state.messages = []
if "schema" not in st.session_state:
    with st.spinner("正在加载数据库表结构..."):
        try:
            st.session_state.schema = extract_schema()
        except Exception as e:
            st.error(f"数据库连接失败: {e}")
            st.stop()

# ---- Sidebar ----
with st.sidebar:
    st.subheader("📋 数据库表结构")
    if st.session_state.schema:
        st.code(st.session_state.schema, language="sql")
    else:
        st.warning("未能获取到任何表结构信息")

    if st.button("🔄 刷新表结构"):
        try:
            st.session_state.schema = extract_schema()
            st.session_state.upload_state = None
            st.rerun()
        except Exception as e:
            st.error(f"刷新失败: {e}")

    st.divider()

    # ---- File Upload ----
    st.subheader("📁 上传数据文件")

    uploaded_file = st.file_uploader(
        "选择 Excel (.xlsx) 或 CSV 文件",
        type=["xlsx", "csv"],
        key="file_uploader",
    )

    if uploaded_file is not None:
        # Read file
        if uploaded_file.name.endswith(".csv"):
            raw_df = pd.read_csv(uploaded_file)
        else:
            xlsx = pd.ExcelFile(uploaded_file)
            sheet_names = xlsx.sheet_names
            selected_sheet = st.selectbox("选择 Sheet", sheet_names)
            raw_df = pd.read_excel(uploaded_file, sheet_name=selected_sheet)

        st.caption(f"共 {len(raw_df)} 行 × {len(raw_df.columns)} 列")
        st.dataframe(raw_df.head(5), use_container_width=True)

        # Inferred types preview
        from db import _infer_column_types
        type_map = _infer_column_types(raw_df)
        type_preview = "\n".join([f"  {c} → {t}" for c, t in type_map.items()])
        with st.expander("🔍 自动推断的字段类型"):
            st.code(type_preview, language="text")

        # Table name
        default_name = uploaded_file.name.rsplit(".", 1)[0].replace(" ", "_")
        table_name = st.text_input("目标表名（英文）", value=default_name)

        # Import mode
        import_mode = st.radio("导入模式", ["replace", "append"], horizontal=True,
                               help="replace = 删除旧表重建; append = 追加到已有表")

        if st.button("📥 确认导入", type="primary"):
            with st.spinner("正在导入数据..."):
                try:
                    n = upload_dataframe(raw_df, table_name, mode=import_mode)
                    st.success(f"导入成功！{table_name} 表共 {n} 行")
                    st.session_state.schema = extract_schema()
                    st.rerun()
                except Exception as e:
                    st.error(f"导入失败: {e}")

    st.divider()
    st.caption("提示：AI 会根据侧边栏的表结构来理解你的数据库")

# ---- Chat History ----
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sql"):
            with st.expander("🔍 查看生成的 SQL"):
                st.code(msg["sql"], language="sql")
        if msg.get("df") is not None and not msg["df"].empty:
            st.dataframe(msg["df"], use_container_width=True)
        if msg.get("fig") is not None:
            st.plotly_chart(msg["fig"], use_container_width=True)

# ---- User Input ----
if user_input := st.chat_input("输入你的数据分析问题，例如：帮我统计每月销售额"):
    # 1. Display user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Generate SQL
    with st.chat_message("assistant"):
        with st.spinner("🤔 AI 正在生成 SQL..."):
            try:
                raw_sql = generate_sql(user_input, st.session_state.schema)
            except Exception as e:
                st.error(f"AI 调用失败: {e}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"AI 调用失败: {e}",
                })
                st.stop()

        # 3. Safety check
        is_safe, err_msg = validate_sql(raw_sql)
        if not is_safe:
            st.error(f"SQL 安全检查未通过: {err_msg}")
            st.code(raw_sql, language="sql")
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"SQL 安全检查未通过: {err_msg}",
                "sql": raw_sql,
            })
            st.stop()

        # 4. Execute query
        with st.spinner("⚡ 正在执行查询..."):
            try:
                df = execute_query(raw_sql)
            except Exception as e:
                st.error(f"SQL 执行失败: {e}")
                st.code(raw_sql, language="sql")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"SQL 执行失败: {e}",
                    "sql": raw_sql,
                })
                st.stop()

        # 5. Display SQL
        st.markdown(f"**📊 查询结果**（共 {len(df)} 行）")
        st.code(raw_sql, language="sql")

        # 6. Display DataFrame
        if df.empty:
            st.warning("查询结果为空，没有匹配的记录。")
            analysis = "没有匹配的数据记录，请确认查询条件是否正确。"
            fig = None
        else:
            if len(df) > MAX_RESULT_ROWS:
                st.warning(f"结果超过 {MAX_RESULT_ROWS} 行，仅显示前 {MAX_RESULT_ROWS} 行")
                df_display = df.head(MAX_RESULT_ROWS)
            else:
                df_display = df

            st.dataframe(df_display, use_container_width=True)

            # 7. Auto chart
            with st.spinner("📈 正在生成图表..."):
                fig = suggest_chart(df_display)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)

            # 8. AI analysis
            with st.spinner("📝 AI 正在分析数据..."):
                try:
                    analysis = analyze_results(user_input, raw_sql, df_display)
                    st.info(analysis)
                except Exception:
                    analysis = f"查询返回了 {len(df)} 条记录。（分析服务暂时不可用）"

        # Save to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": analysis,
            "sql": raw_sql,
            "df": df.head(MAX_RESULT_ROWS) if not df.empty else None,
            "fig": fig,
        })
