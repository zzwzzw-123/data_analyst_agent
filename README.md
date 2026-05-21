# 🤖 AI 数据分析师 Agent

基于多 Agent 协作的智能数据分析系统，支持自然语言查询、自动生成 SQL、数据可视化、洞察报告生成。

## ✨ 核心功能

- **自然语言转 SQL**: 将用户问题自动转换为 SQL 查询
- **智能意图识别**: 分析用户需求，提取关键信息
- **数据可视化**: 自动生成合适的图表
- **洞察报告**: 生成包含业务建议的完整分析报告
- **多 Agent 协作**: 意图识别 → SQL生成 → 数据查询 → 可视化 → 洞察报告

## 🏗️ 架构设计

```
用户查询
    ↓
[意图识别 Agent] - 分析查询类型、目标指标、维度
    ↓
[SQL 生成 Agent] - 生成并执行 SQL 查询
    ↓
[Python 分析 Agent] - 统计分析、异常检测
    ↓
[可视化 Agent] - 生成图表推荐和可视化
    ↓
[洞察报告 Agent] - 生成洞察和业务建议
    ↓
完整分析报告
```

## 📁 项目结构

```
data_analyst_agent/
├── agents/                 # Agent 模块
│   ├── __init__.py
│   ├── intent_agent.py     # 意图识别 Agent
│   ├── sql_agent.py        # SQL 生成 Agent
│   ├── python_agent.py     # Python 分析 Agent
│   ├── visualization_agent.py  # 可视化 Agent
│   ├── insight_agent.py    # 洞察报告 Agent
│   └── coordinator.py      # Agent 协调器
├── config.py               # 配置文件
├── llm_client.py          # LLM 客户端
├── database.py            # 数据库管理
├── data_generator.py      # 示例数据生成
├── main.py                # 主程序入口
├── requirements.txt       # 依赖包
├── .env.example          # 环境变量示例
└── README.md             # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
```

### 3. 运行示例

```bash
# 单次查询
python main.py "最近3个月的销售额趋势如何？"

# 交互式模式
python main.py --interactive

# 演示模式（运行预设示例）
python main.py --demo

# 初始化数据库
python main.py --setup
```

## 💡 使用示例

### 示例 1: 销售数据分析

```bash
python main.py "各产品类别的销售额占比是多少？"
```

### 示例 2: 用户行为分析

```bash
python main.py -t user_behavior "用户最活跃的时间段是什么时候？"
```

### 示例 3: 库存分析

```bash
python main.py -t inventory "哪些产品库存低于安全库存？"
```

## 📊 支持的查询类型

- **趋势分析**: "最近3个月的销售额趋势"
- **对比分析**: "线上和线下渠道的销售额对比"
- **占比分析**: "各产品类别的销售额占比"
- **排名分析**: "销售额排名前10的产品"
- **异常检测**: "找出销售额异常的数据"
- **相关性分析**: "销售额和利润的相关性"

## 🔧 配置说明

### 环境变量 (.env)

```env
OPENAI_API_KEY=your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4
```

### 支持的模型

- `gpt-4` (推荐)
- `gpt-3.5-turbo`
- 其他兼容 OpenAI API 的模型

## 📈 输出结果

系统会生成以下输出：

1. **数据查询结果**: JSON 格式的数据
2. **可视化图表**: 保存在 `output/charts/` 目录
3. **分析报告**: Markdown 格式，保存在 `output/reports/` 目录

## 🎯 核心 Agent 说明

### 意图识别 Agent
- 分析用户查询的真实意图
- 提取查询类型、目标指标、维度、筛选条件
- 评估查询复杂度

### SQL 生成 Agent
- 根据意图和表结构生成 SQL
- 支持多表关联查询
- SQL 安全性验证

### Python 分析 Agent
- 执行统计分析（描述性统计、分布、相关性）
- 异常值检测
- 趋势分析

### 可视化 Agent
- 智能推荐图表类型
- 支持多种图表：折线图、柱状图、饼图、散点图、热力图等
- 自动生成图表标题和样式

### 洞察报告 Agent
- 生成关键发现
- 提供业务建议
- 风险评估
- 输出完整的 Markdown 报告

## 📝 申请表格填写示例

如果你需要填写类似图片中的申请表格，可以使用以下描述：

```
我构建了一个基于多 Agent 协作的智能数据分析系统。它能自动理解用户的自然语言查询，
通过意图识别 Agent 分析查询类型，SQL 生成 Agent 将查询转换为 SQL，Python 分析 Agent
执行统计分析，可视化 Agent 生成图表，最后由洞察报告 Agent 生成包含业务建议的完整报告。

系统核心特点：
1. 多 Agent 协作架构：5 个专业 Agent 协同工作
2. 端到端自动化：自然语言 → SQL → 可视化 → 洞察报告
3. 智能意图识别：准确理解用户真实需求
4. 自适应可视化：根据数据特征推荐最佳图表

技术栈：Python, OpenAI API, SQLite, Pandas, Matplotlib, Seaborn
```

## 🔒 安全说明

- 只允许执行 SELECT 查询，禁止 DELETE/UPDATE/DROP 等危险操作
- SQL 生成后会进行安全性验证
- 支持参数化查询防止 SQL 注入

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 📄 许可证

MIT License
