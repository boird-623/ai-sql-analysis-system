"""生成面试问答 Word 文档"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

doc = Document()

# --- Style setup ---
style = doc.styles["Normal"]
style.font.name = "微软雅黑"
style.font.size = Pt(11)
style.paragraph_format.line_spacing = 1.5

# --- Title ---
title = doc.add_heading("AI 智能 SQL 数据分析系统 — 面试问答", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta_run = meta.add_run(f"技术栈：Python + DeepSeek 大模型 + MySQL + Streamlit\n生成日期：{datetime.now().strftime('%Y-%m-%d')}")
meta_run.font.size = Pt(10)
meta_run.font.color.rgb = RGBColor(128, 128, 128)

doc.add_paragraph()

# ===== Q&A Content =====
qa_pairs = [
    # ============ 架构设计 ============
    (
        "Q1: 请简单介绍一下这个项目的背景和目标？",
        "这是一个基于大模型的自然语言转 SQL（NL2SQL）数据分析系统。核心目标是让不懂 SQL 的业务人员"
        "通过中文自然语言即可完成数据查询、可视化和分析。用户输入「帮我统计每月销售额」，系统自动"
        "完成 SQL 生成、数据库查询、图表绘制和文字分析的全链路。技术栈是 Python + DeepSeek + MySQL + Streamlit。"
    ),
    (
        "Q2: 项目的整体架构是怎样的？各模块如何协作？",
        "项目采用分层架构，共 7 个核心模块：\n\n"
        "• app.py — Streamlit 前端，聊天式 UI，流程编排中心\n"
        "• llm.py — DeepSeek API 调用层，负责 SQL 生成和数据分析\n"
        "• db.py — 数据库层，Schema 提取、查询执行、文件导入\n"
        "• safety.py — SQL 安全校验，防止危险操作\n"
        "• chart.py — 自动图表生成，根据数据特征选择图表类型\n"
        "• prompts.py — 提示词模板，注入 Schema 和业务规则\n"
        "• config.py — 配置管理，从环境变量读取敏感信息\n\n"
        "数据流：用户输入 → LLM 生成 SQL → 安全校验 → MySQL 执行 → DataFrame\n"
        "→ 图表自动生成 + AI 分析 → Streamlit 渲染。Schema 在会话启动时提取并缓存。"
    ),
    (
        "Q3: 为什么选择 Streamlit 而不是 Flask/Django + 前端框架？",
        "Streamlit 是 Python 数据应用的首选方案，几个关键原因：\n\n"
        "1. 开发效率高 — 纯 Python，无需写 HTML/CSS/JS，整个 UI 一个文件搞定\n"
        "2. 原生支持 DataFrame 渲染和 Plotly 图表嵌入\n"
        "3. 内置聊天组件（chat_message、chat_input），天然适合对话式 AI 场景\n"
        "4. 会话状态管理（session_state）开箱即用\n\n"
        "如果后续需要更复杂的前端交互或移动端适配，可以迁移到 FastAPI + React，但 MVP 阶段 Streamlit 是最优解。"
    ),

    # ============ NL2SQL 核心 ============
    (
        "Q4: NL2SQL 的核心难点是什么？你是怎么解决的？",
        "NL2SQL 有四个核心难点：\n\n"
        "难点 1：LLM 不了解数据库结构\n"
        "解决方案：Session 启动时自动提取完整 Schema（表名、列名、类型、主键、外键、关联关系），注入到系统提示词中，让 LLM 在生成 SQL 前充分了解数据库全貌。\n\n"
        "难点 2：LLM 生成不稳定，会出现语法错误或幻觉字段\n"
        "解决方案：① temperature 降到 0.1 保证确定性；② 提示词中明确禁止 CREATE/INSERT/DELETE；"
        "③ 代码层正则校验 SQL 合法性；④ 执行失败时展示完整 SQL 方便排查。\n\n"
        "难点 3：自然语言的歧义性\n"
        "解决方案：在提示词中加入 Few-shot 示例，明确 SQL 风格偏好（中文别名、DATE_FORMAT 格式化日期、金额保留两位小数），引导 LLM 输出规范 SQL。\n\n"
        "难点 4：多表关联的场景（JOIN）\n"
        "解决方案：Schema 提取时专门生成「表关联关系」摘要，用自然语言和 SQL 示例双重描述 JOIN 条件。"
    ),
    (
        "Q5: 你是如何设计 Prompt 的？有哪些调优经验？",
        "Prompt 设计遵循结构化原则，包含四个核心部分：\n\n"
        "1. 角色设定：\"你是一个专业的 MySQL SQL 分析师\"，设定专业角色\n"
        "2. 上下文注入：完整的数据库 Schema（表、列、类型、主键、外键、关联关系）\n"
        "3. 规则约束：8 条具体规则（只允许 SELECT、用中文别名、日期格式化、金额保留小数、不要反问等）\n"
        "4. Few-shot 示例：3 个覆盖不同场景的示例（聚合统计、分组查询、时间序列）\n\n"
        "调优经验：\n"
        "• Temperature=0.1 是关键——SQL 生成不需要创意，要确定性\n"
        "• 明确写「只返回纯 SQL，不要 ```sql 代码块」避免输出不可执行\n"
        "• Schema 要去噪——去掉 ENGINE、CHARSET 等非关键信息，节省 Token\n"
        "• 示例要覆盖用户的真实业务场景，泛化能力更强"
    ),
    (
        "Q6: 如果用户输入的 SQL 查询很复杂，涉及多表 JOIN 和子查询，系统能处理吗？",
        "能。系统提示词中已包含完整的表关联关系信息（外键 → 主键映射），LLM 能正确生成多表 JOIN。"
        "DeepSeek-chat 模型对复杂 SQL（WITH CTE、子查询、多表 JOIN、窗口函数）支持良好。"
        "不过实际效果取决于：① Schema 描述是否清晰；② 用户需求的明确程度；③ 模型能力边界。"
        "如果未来遇到超复杂场景，可以考虑引入 Chain-of-Thought 或分步生成策略。"
    ),

    # ============ 安全设计 ============
    (
        "Q7: 系统中做了哪些安全防护措施？如何防止 SQL 注入和误操作？",
        "系统采用 6 层纵深防御架构：\n\n"
        "Layer 1 — Prompt 约束：明确禁止 INSERT/UPDATE/DELETE/DROP/ALTER/CREATE 等所有写操作\n"
        "Layer 2 — 代码正则校验（safety.py）：SQL 必须以 SELECT 或 WITH 开头，黑名单匹配 17 种危险关键字\n"
        "Layer 3 — 数据库只读用户：建议生产环境创建仅有 SELECT 权限的 MySQL 用户\n"
        "Layer 4 — 查询超时：pymysql 设置 read_timeout=30s，防止慢查询阻塞\n"
        "Layer 5 — 结果上限：MAX_RESULT_ROWS=1000，防止大结果集撑爆内存\n"
        "Layer 6 — 用户输入仅通过 LLM 处理，永不直接拼接到 SQL\n\n"
        "关于 SQL 注入：用户输入不直接拼接 SQL，始终经过 LLM 生成 → 正则校验 → 参数化执行三层过滤，注入攻击面极小。"
    ),

    # ============ 技术细节 ============
    (
        "Q8: 数据库 Schema 是如何提取的？为什么要做解析而不是直接用 SHOW CREATE TABLE？",
        "Schema 提取流程：\n\n"
        "1. SHOW TABLES 获取所有表名\n"
        "2. 对每张表执行 SHOW CREATE TABLE\n"
        "3. 正则解析提取：列定义（列名、类型、默认值）、主键约束、外键约束\n"
        "4. 单独生成「表关联关系」章节，用自然语言描述 JOIN 条件\n\n"
        "做解析的原因：原始 SHOW CREATE TABLE 输出包含大量无关信息（ENGINE、CHARSET、COLLATE、"
        "AUTO_INCREMENT 值、索引等），直接注入会浪费 Token 并干扰 LLM 注意力。"
        "精简后的 Schema 只保留对 SQL 生成有关键影响的信息，Token 消耗减少约 40%。"
    ),
    (
        "Q9: 图表类型是用户指定还是自动判断？判断逻辑是什么？",
        "图表类型由系统自动判断，基于 DataFrame 的列类型和数据行数，采用启发式决策树：\n\n"
        "• 有日期列 + 数值列 → 折线图（时间序列趋势）\n"
        "• 有分类列 + 单个数值列 + 行数 ≤ 8 → 饼图（比例分布）\n"
        "• 有分类列 + 数值列 → 柱状图（对比统计）\n"
        "• 多指标数值列 → 分组柱状图\n"
        "• 两个数值列无分类 → 散点图\n"
        "• 无可用图表 → 纯表格展示\n\n"
        "日期检测同时覆盖 datetime64 类型和字符串类型（自动尝试 pd.to_datetime 解析）。"
    ),
    (
        "Q10: DeepSeek API 调用失败或返回非法 SQL 时，系统如何处理？",
        "系统在每个环节都有异常处理和降级策略：\n\n"
        "1. LLM 调用异常 → 捕获后展示错误信息，不中断会话\n"
        "2. LLM 返回内容被 ```sql 标记包裹 → _clean_sql() 自动剥离\n"
        "3. SQL 安全校验不通过 → 拒绝执行，展示 SQL 原文 + 违规原因\n"
        "4. MySQL 执行失败 → 捕获异常，展示 SQL 原文 + MySQL 错误信息\n"
        "5. 查询结果为空 → 友好提示「没有匹配的记录」\n"
        "6. AI 分析调用失败 → 降级为简单的记录数统计\n\n"
        "所有错误不会暴露系统内部详情给最终用户，确保安全性。"
    ),

    # ============ 扩展与优化 ============
    (
        "Q11: 如果数据库有上百张表，Schema 注入到 Prompt 里会超 Token 限制，怎么办？",
        "当前方案适用于中小规模数据库（< 50 张表）。对于大库，可以升级为：\n\n"
        "1. 语义路由 — 先用 embedding 对用户问题做向量检索，匹配最相关的 5-10 张表，只注入相关 Schema\n"
        "2. 表名摘要 — 先注入表名列表 + 每表一行描述，让 LLM 选择需要哪些表，再动态注入详细 Schema\n"
        "3. Schema 压缩 — 进一步精简列信息，省略不重要的列，使用 JSON Schema 格式减少 Token\n\n"
        "这是典型的 RAG（检索增强生成）应用场景。"
    ),
    (
        "Q12: 如果要推广到生产环境，需要考虑哪些方面？",
        "从 MVP 到生产，核心改造点：\n\n"
        "1. 性能：引入 SQL 缓存（相同问题直接返回缓存结果），查询结果 Redis 缓存\n"
        "2. 权限：接入企业 SSO/权限系统，不同用户看到的表不同（行级/列级权限）\n"
        "3. 可观测性：接入日志系统记录每次查询（用户、问题、生成 SQL、耗时、是否成功）\n"
        "4. 优化：SQL 执行计划分析，大表查询建议加索引\n"
        "5. 部署：Docker 容器化 + Nginx 反向代理 + HTTPS\n"
        "6. 评估：建立 SQL 准确性测试集，持续监控生成质量\n"
        "7. 并发：当前 Streamlit 内置 Tornado 可支撑少量并发，高并发需换 FastAPI + 异步架构"
    ),
    (
        "Q13: 支持哪些数据源？除了文件上传还有其他方式吗？",
        "当前支持两种数据接入方式：\n\n"
        "1. 直连 MySQL 数据库 — 配置连接信息后自动读取已有表\n"
        "2. 文件上传 — 侧边栏上传 Excel (.xlsx) 或 CSV 文件，自动建表并导入\n\n"
        "文件上传做了智能类型推断（整数、小数、日期、布尔、字符串），支持覆盖和追加两种模式，"
        "批量插入每 1000 行一批次处理。\n\n"
        "扩展方向：可接入数据仓库（ClickHouse、StarRocks）、API 数据源、甚至直接上传 PDF/图片做分析。"
    ),

    # ============ 项目实战 ============
    (
        "Q14: 在这个项目中你遇到的最大技术挑战是什么？怎么解决的？",
        "最大的挑战是 SQL 生成的准确性问题，特别是多表 JOIN 场景。\n\n"
        "一开始直接用原始的 SHOW CREATE TABLE 输出做 Schema，LLM 频繁生成不存在的列名"
        "（如把 order_items.order_id 写成 orders.order_id）。\n\n"
        "解决过程：\n"
        "1. 分析了 20+ 次失败查询，发现 80% 是 JOIN 字段归属错误\n"
        "2. 重写了 Schema 提取逻辑，专门解析外键约束\n"
        "3. 新增「表关联关系」章节，用自然语言明确声明："
        "\"order_items.order_id -> orders.id (JOIN: order_items JOIN orders ON order_items.order_id = orders.id)\"\n"
        "4. 将 SHOW CREATE TABLE 信息精简，去掉 ENGINE/CHARSET 等噪音\n\n"
        "改动后 JOIN 相关查询准确率从约 60% 提升到 90%+。"
    ),
    (
        "Q15: 这个项目还有哪些可以改进的地方？",
        "短期改进（1-2 周）：\n"
        "• 支持用户手动选择图表类型（目前纯自动）\n"
        "• 支持导出查询结果为 Excel/CSV\n"
        "• 增加对话历史管理（清空、导出）\n\n"
        "中期改进（1-2 月）：\n"
        "• 引入 RAG 架构支持大数据量 Schema\n"
        "• SQL 执行前做 EXPLAIN 分析并提示性能风险\n"
        "• 支持多轮对话上下文（追问不用重复描述需求）\n\n"
        "长期改进：\n"
        "• 接入更多数据源（ClickHouse、PostgreSQL）\n"
        "• 构建 SQL 准确度评估体系（自动回归测试）\n"
        "• 探索 Agent 模式——AI 自主决定是否需要多步分析"
    ),
]

# --- Write Q&A ---
for i, (question, answer) in enumerate(qa_pairs, 1):
    # Question heading
    q_heading = doc.add_heading(question, level=2)
    for run in q_heading.runs:
        run.font.color.rgb = RGBColor(0, 70, 140)

    # Answer paragraph
    for paragraph_text in answer.split("\n\n"):
        p = doc.add_paragraph()
        paragraph_text = paragraph_text.strip()
        # Handle bullet points
        if paragraph_text.startswith("• ") or paragraph_text.startswith("1. "):
            p.style = doc.styles["List Bullet"]
            p.text = paragraph_text
        else:
            p.text = paragraph_text

    doc.add_paragraph()  # spacing

# --- Footer ---
doc.add_paragraph()
footer = doc.add_paragraph()
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer_run = footer.add_run("— End —")
footer_run.font.size = Pt(10)
footer_run.font.color.rgb = RGBColor(150, 150, 150)

# --- Save ---
output_path = "E:/my-ai-project/面试问答_AI智能SQL数据分析系统.docx"
doc.save(output_path)
print(f"Document saved to: {output_path}")
