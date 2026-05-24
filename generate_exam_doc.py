"""生成 AI 大模型开发助理 笔试题 Word 文档"""
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

doc = Document()

style = doc.styles["Normal"]
style.font.name = "微软雅黑"
style.font.size = Pt(10.5)
style.paragraph_format.line_spacing = 1.4

# ===== 试卷头 =====
title = doc.add_heading("AI 大模型开发助理 — 笔试试卷", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run(f"考试时间：60分钟 | 满分：100分 | 题型：选择 + 简答 + 编程 + 场景设计\n").font.size = Pt(9)
info.add_run(f"生成日期：{datetime.now().strftime('%Y-%m-%d')}").font.size = Pt(9)

doc.add_paragraph()

# ===== 考生信息 =====
h = doc.add_heading("考生信息", level=3)
table = doc.add_table(rows=3, cols=4, style="Table Grid")
cells = [
    ("姓名：_________", "专业：_________", "学历：_________", ""),
    ("联系电话：_________", "邮箱：________________", "", ""),
]
for r, row_data in enumerate(cells):
    for c, text in enumerate(row_data):
        table.cell(r, c).text = text

doc.add_paragraph()

# ===== Part 1: 选择题 =====
doc.add_heading("第一部分：选择题（每题 4 分，共 20 分）", level=1)

choices = [
    (
        "1. 在调用 DeepSeek / OpenAI API 时，`temperature` 参数设为 0.1 的主要目的是？",
        [
            "A. 让模型回答更有创造力",
            "B. 降低模型输出速度",
            "C. 提高输出的确定性和可复现性",
            "D. 减少 API 调用费用",
        ],
        "C"
    ),
    (
        "2. 关于 RAG（检索增强生成），以下哪个描述是正确的？",
        [
            "A. RAG 是对大模型做微调的一种技术",
            "B. RAG 通过检索外部知识库，将相关信息注入 Prompt 以提高回答准确性",
            "C. RAG 只能在 LangChain 框架中使用",
            "D. RAG 必须使用 GPU 才能运行",
        ],
        "B"
    ),
    (
        "3. 在 Prompt Engineering 中，Few-shot prompting 指的是？",
        [
            "A. 给模型提供一个完整的答案模板",
            "B. 在 Prompt 中给出几个示例，引导模型学习输出格式和模式",
            "C. 将 Prompt 分成多个小段逐步输入",
            "D. 使用多个模型同时推理",
        ],
        "B"
    ),
    (
        "4. 以下 Python 异步编程写法正确的是？",
        [
            "A. async def fetch(): return requests.get(url)",
            "B. def fetch(): await requests.get(url)",
            "C. async def fetch(): return await httpx.AsyncClient().get(url)",
            "D. await def fetch(): return requests.get(url)",
        ],
        "C"
    ),
    (
        "5. 用户输入「帮我统计上个月销售额」，以下哪种 SQL 是由 NL2SQL 系统最可能正确生成的？",
        [
            "A. DELETE FROM orders WHERE month = '上个月'",
            "B. SELECT SUM(amount) FROM orders WHERE order_date >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH)",
            "C. SELECT * FROM orders",
            "D. INSERT INTO orders VALUES ('销售额', '上个月')",
        ],
        "B"
    ),
]

for q_text, options, _ in choices:
    p = doc.add_paragraph()
    p.add_run(q_text).bold = True
    for opt in options:
        doc.add_paragraph(f"    {opt}")

doc.add_paragraph()

# ===== Part 2: 简答题 =====
doc.add_heading("第二部分：简答题（每题 10 分，共 30 分）", level=1)

short_answers = [
    (
        "1. 一个 NL2SQL 系统的用户输入「帮我看看销量情况」，LLM 却生成了错误的 SQL。请列举至少 3 个可能导致失败的原因，并逐一说明解决思路。\n\n（答题要点参考：Schema 不完整/不清晰、自然语言模糊性、缺乏业务上下文、Prompt 设计不合理等）",
    ),
    (
        "2. 某企业数据库有 200 张表，每张表平均 20 个字段。直接把全部 Schema 注入 Prompt 会超出 Token 限制。请设计一种方案解决此问题，描述方案原理和实现思路。\n\n（答题要点参考：基于 Embedding 的语义检索 RAG、表名摘要路由、动态 Schema 注入等）",
    ),
    (
        "3. 请说明一条完整的 RAG 流程包含哪些步骤？每个步骤用一句话描述其作用。\n\n（答题要点参考：文档加载 → 文本切片 → Embedding 向量化 → 向量存储 → 用户问题 → 向量检索 → 拼接上下文 → 调用 LLM 生成回答）",
    ),
]

for q_text in short_answers:
    p = doc.add_paragraph()
    p.add_run(q_text).bold = True
    doc.add_paragraph()

# ===== Part 3: 编程题 =====
doc.add_heading("第三部分：编程题（每题 15 分，共 30 分）", level=1)

doc.add_paragraph()
p = doc.add_paragraph()
p.add_run("1. SQL 安全校验函数（15 分）").bold = True

doc.add_paragraph(
    "请编写一个 Python 函数 `validate_sql(sql: str) -> bool`，"
    "要求：只允许 SELECT 和 WITH（CTE）查询通过，禁止任何 INSERT / UPDATE / DELETE / DROP / ALTER / TRUNCATE 操作。"
    "请写出完整代码并说明你的设计思路。"
)
doc.add_paragraph()

# Code placeholder
code_box = doc.add_paragraph()
code_box.add_run("答题区域：\n\n\n\n\n\n\n\n\n\n").font.color.rgb = RGBColor(180, 180, 180)

doc.add_paragraph()
p = doc.add_paragraph()
p.add_run("2. 异步 API 调用封装（15 分）").bold = True

doc.add_paragraph(
    "请用 Python 编写一个异步函数 `async def chat_with_llm(prompt: str, api_key: str) -> str`，"
    "使用 OpenAI 兼容 SDK 调用大模型 API。要求：\n"
    "① 使用异步方式调用，不阻塞事件循环\n"
    "② 设置合理的超时时间\n"
    "③ 处理可能的异常（网络超时、API 返回错误等）\n"
    "④ 设置 temperature=0.1, max_tokens=2000"
)
doc.add_paragraph()

code_box = doc.add_paragraph()
code_box.add_run("答题区域：\n\n\n\n\n\n\n\n\n\n").font.color.rgb = RGBColor(180, 180, 180)

# ===== Part 4: 场景设计题 =====
doc.add_heading("第四部分：场景设计题（20 分）", level=1)

doc.add_paragraph()
p = doc.add_paragraph()
p.add_run("综合设计题（20 分）").bold = True

doc.add_paragraph(
    "你刚入职一家电商公司，技术负责人交给你一个任务：\n\n"
    "「公司的运营团队（不懂 SQL）每天需要从数据库里拉各种销售报表，"
    "每次都要找开发写 SQL，效率很低。请你设计一个 AI 驱动的方案，让运营人员用中文就能自助查询数据。」\n\n"
    "请从以下维度给出你的技术方案："
)

dimensions = [
    "a) 系统架构设计（用文字描述或画架构图，说明各模块职责和数据流）",
    "b) Prompt 设计思路（系统提示词的核心结构和关键约束）",
    "c) 安全防护措施（至少列出 3 层防护）",
    "d) 你认为最大的技术风险是什么？如何降低这个风险？",
    "e) 从 MVP 到上线的演进路线是怎样的？",
]
for dim in dimensions:
    doc.add_paragraph(f"    {dim}")

doc.add_paragraph()

code_box = doc.add_paragraph()
code_box.add_run("答题区域：\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n").font.color.rgb = RGBColor(180, 180, 180)

# ===== 参考答案 =====
doc.add_page_break()
doc.add_heading("参考答案与评分标准（面试官用）", level=1)

doc.add_heading("第一部分：选择题", level=2)
answers_part1 = [
    ("1. C", "temperature 越低，输出越确定，适合代码/SQL 生成等需要精确结果的场景。"),
    ("2. B", "RAG = Retrieval Augmented Generation，核心是在推理前检索外部知识。"),
    ("3. B", "Few-shot 是在 Prompt 中提供示例，让模型模仿格式和推理模式。"),
    ("4. C", "异步函数需要用 async 声明，await 调用异步库（如 httpx），requests 是同步库不能 await。"),
    ("5. B", "正确的 NL2SQL 应该生成安全的 SELECT 查询，对日期做函数转换而非字面量匹配。"),
]
for a, explain in answers_part1:
    doc.add_paragraph(f"{a} — {explain}")

doc.add_heading("第二部分：简答题（评分要点）", level=2)

rubrics_short = [
    (
        "第 1 题（10分）",
        "评分要点：\n"
        "• 指出 Schema 缺失/不完整问题 → 建议注入完整表结构和关联关系（3分）\n"
        "• 指出自然语言模糊性问题 → 建议 Prompt 中加 Few-shot 示例和明确规则（3分）\n"
        "• 指出模型参数问题 → temperature 控制、缺乏约束规则（2分）\n"
        "• 额外加分：提到业务术语映射、同义词处理、多轮对话澄清等（2分）"
    ),
    (
        "第 2 题（10分）",
        "评分要点：\n"
        "• 提出使用 Embedding + 向量检索方案（4分）\n"
        "• 描述完整流程：用户问题 → Embedding → 检索最相关表 → 注入相关 Schema → LLM 生成 SQL（3分）\n"
        "• 提到 ChromaDB/FAISS/Milvus 等具体向量库（2分）\n"
        "• 额外加分：提到表名摘要预路由、混合检索等优化（1分）"
    ),
    (
        "第 3 题（10分）",
        "评分要点：\n"
        "• 完整描述 6 个核心步骤，每步 1.5 分（共 9 分）\n"
        "• 指出 Embedding 模型选择考量（中文支持、维度、速度）（1分）"
    ),
]
for title, rubric in rubrics_short:
    p = doc.add_paragraph()
    p.add_run(title).bold = True
    doc.add_paragraph(rubric)
    doc.add_paragraph()

doc.add_heading("第三部分：编程题（参考答案）", level=2)

# Reference answer for Q1
p = doc.add_paragraph()
p.add_run("第 1 题参考答案：").bold = True
doc.add_paragraph("""import re

FORBIDDEN = [
    r"\\bINSERT\\b", r"\\bUPDATE\\b", r"\\bDELETE\\b",
    r"\\bDROP\\b", r"\\bALTER\\b", r"\\bTRUNCATE\\b",
    r"\\bCREATE\\b", r"\\bEXEC\\b",
]

def validate_sql(sql: str) -> bool:
    sql_upper = sql.strip().upper()
    # 1. 必须以 SELECT 或 WITH 开头
    if not (sql_upper.startswith("SELECT") or sql_upper.startswith("WITH")):
        return False
    # 2. 不包含任何禁止的关键字
    for pattern in FORBIDDEN:
        if re.search(pattern, sql_upper):
            return False
    return True

# 设计思路：双层防护——
# 第一层：检查开头关键字（结构约束）
# 第二层：正则匹配危险操作（内容约束）""")

doc.add_paragraph()

# Reference answer for Q2
p = doc.add_paragraph()
p.add_run("第 2 题参考答案：").bold = True
doc.add_paragraph("""import asyncio
from openai import AsyncOpenAI

async def chat_with_llm(prompt: str, api_key: str) -> str:
    client = AsyncOpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com/v1",
        timeout=30.0,          # 30秒超时
        max_retries=2,          # 最多重试2次
    )
    try:
        response = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"调用失败: {e}"

# 设计要点：
# ① 使用 AsyncOpenAI 支持异步
# ② timeout + max_retries 保证可靠性
# ③ try/except 捕获所有异常，不向上抛异常""")

doc.add_paragraph()
doc.add_heading("第四部分：场景设计题（评分要点）", level=2)

rubric_design = """评分维度（共 20 分）：

a) 架构设计（5分）
    • 前端交互层（Streamlit/Chat UI）（1分）
    • LLM 调用层（NL2SQL 生成）（1分）
    • 数据库层（Schema 提取 + 查询执行）（1分）
    • 安全层（SQL 校验 + 权限控制）（1分）
    • 各模块间数据流描述清晰（1分）

b) Prompt 设计（4分）
    • 系统角色设定（1分）
    • Schema 注入方案（1分）
    • 规则约束（只读、格式化、中文别名）（1分）
    • Few-shot 示例（1分）

c) 安全防护（4分）
    • Prompt 层约束（1分）—— 只允许 SELECT
    • 代码校验层（1分）—— 正则/关键字过滤
    • 数据库权限层（1分）—— 只读用户
    • 额外加分：查询超时、结果行数限制（1分）

d) 技术风险（4分）
    • 识别出「SQL 生成准确性」是最大风险（2分）
    • 提出具体降低风险措施：Schema 优化、评估测试集、日志监控（2分）

e) 演进路线（3分）
    • MVP：单用户 Web 原型（1分）
    • 迭代：权限管理、多数据库、导出功能（1分）
    • 成熟：缓存、监控、CI/CD、私有化部署（1分）"""

doc.add_paragraph(rubric_design)

# ===== 评分总结表 =====
doc.add_paragraph()
doc.add_heading("评分汇总表", level=2)

score_table = doc.add_table(rows=8, cols=4, style="Table Grid")
score_headers = ["部分", "题型", "满分", "得分"]
for i, h_text in enumerate(score_headers):
    score_table.cell(0, i).text = h_text
    for p in score_table.cell(0, i).paragraphs:
        for run in p.runs:
            run.bold = True

score_data = [
    ("第一部分", "选择题 × 5", "20", ""),
    ("第二部分", "简答题 × 3", "30", ""),
    ("第三部分", "编程题 × 2", "30", ""),
    ("第四部分", "场景设计题", "20", ""),
    ("", "合计", "100", ""),
    ("", "达到 60 分进入面试", "", ""),
    ("", "达到 80 分优先录用", "", ""),
]
for r, (a, b, c, d) in enumerate(score_data, 1):
    score_table.cell(r, 0).text = a
    score_table.cell(r, 1).text = b
    score_table.cell(r, 2).text = c
    score_table.cell(r, 3).text = d

# ===== Save =====
output_path = "E:/my-ai-project/AI大模型开发助理_笔试题.docx"
doc.save(output_path)
print(f"Saved to: {output_path}")
print("Done!")
