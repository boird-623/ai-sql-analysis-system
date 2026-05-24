import re
from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL
from prompts import SYSTEM_PROMPT_TEMPLATE, ANALYSIS_PROMPT_TEMPLATE

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
    return _client


def generate_sql(user_question: str, schema: str) -> str:
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(schema=schema)
    response = _get_client().chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question},
        ],
        temperature=0.1,
        max_tokens=1000,
    )
    sql = response.choices[0].message.content.strip()
    sql = _clean_sql(sql)
    return sql


def analyze_results(user_question: str, sql: str, df) -> str:
    data_sample = df.head(20).to_string(index=False)
    prompt = ANALYSIS_PROMPT_TEMPLATE.format(
        user_question=user_question,
        sql=sql,
        data_sample=data_sample,
    )
    response = _get_client().chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=500,
    )
    return response.choices[0].message.content.strip()


def _clean_sql(sql: str) -> str:
    """Strip ```sql ... ``` fences if the model outputs them despite instructions."""
    sql = re.sub(r"^```(?:sql)?\s*\n?", "", sql)
    sql = re.sub(r"\n?\s*```$", "", sql)
    return sql.strip()
