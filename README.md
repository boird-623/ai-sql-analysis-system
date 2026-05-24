# AI 智能 SQL 数据分析系统

基于 DeepSeek 大模型的智能数据分析平台，用自然语言描述需求，AI 自动生成 SQL、执行查询、可视化图表并输出分析结论。

## 功能特性

- **自然语言交互** — 中文描述分析需求，无需手写 SQL
- **自动 SQL 生成** — DeepSeek 大模型理解表结构并生成安全查询
- **SQL 安全校验** — 自动拦截 DELETE / DROP / UPDATE 等危险操作
- **智能可视化** — 根据查询结果自动推荐柱状图、折线图、饼图等图表
- **AI 结果解读** — 对查询结果自动生成分析摘要和洞察

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Streamlit |
| AI 模型 | DeepSeek (OpenAI 兼容接口) |
| 数据库 | MySQL |
| 可视化 | Plotly + Pandas |
| 安全 | 语句正则校验 + 查询超时限制 |

## 项目结构

```
.
├── app.py              # Streamlit 主应用入口
├── llm.py              # DeepSeek API 调用封装
├── db.py               # MySQL 连接、Schema 提取、查询执行
├── prompts.py          # LLM 提示词模板
├── safety.py           # SQL 安全校验
├── chart.py            # 图表自动推荐与渲染
├── config.py           # 环境变量配置
├── init_sample_data.sql # 示例数据初始化脚本
└── requirements.txt    # Python 依赖
```

## 快速开始

### 1. 环境准备

```bash
pip install -r requirements.txt
```

### 2. 配置数据库

```bash
cp .env.example .env
# 编辑 .env 填入你的 MySQL 连接信息和 DeepSeek API Key
```

### 3. 初始化示例数据（可选）

```bash
mysql -u root -p < init_sample_data.sql
```

### 4. 启动应用

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501` 即可使用。

## 使用示例

> "上个月销售额最高的 10 个产品是什么？"
>
> "按地区统计用户数量，用饼图展示"
>
> "分析最近 30 天的订单趋势"

## 截图

<!-- 在此处粘贴应用截图 -->

<img width="2520" height="1179" alt="image" src="https://github.com/user-attachments/assets/9a067934-c962-4336-b9a5-32c5c97902e4" />
<img width="2529" height="1149" alt="image" src="https://github.com/user-attachments/assets/3efcb326-1ff3-4552-878a-baab6ae9810d" />


## License

MIT
