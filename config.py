"""
数据分析师 Agent 配置文件
"""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI API 配置
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# Agent 配置
AGENT_CONFIG = {
    "intent_agent": {
        "name": "意图识别Agent",
        "description": "分析用户查询意图，提取关键信息",
        "temperature": 0.3
    },
    "sql_agent": {
        "name": "SQL生成Agent", 
        "description": "将自然语言转换为SQL查询",
        "temperature": 0.2
    },
    "python_agent": {
        "name": "Python分析Agent",
        "description": "生成Python代码进行数据分析",
        "temperature": 0.3
    },
    "viz_agent": {
        "name": "可视化Agent",
        "description": "生成数据可视化图表",
        "temperature": 0.4
    },
    "insight_agent": {
        "name": "洞察报告Agent",
        "description": "生成数据洞察和业务建议",
        "temperature": 0.5
    }
}

# 数据库配置
DB_CONFIG = {
    "type": "sqlite",
    "path": "data/analytics.db"
}

# 可视化配置
VIZ_CONFIG = {
    "default_style": "seaborn",
    "color_palette": "husl",
    "figure_size": (12, 6),
    "dpi": 100
}

# 输出配置
OUTPUT_CONFIG = {
    "charts_dir": "output/charts",
    "reports_dir": "output/reports",
    "data_dir": "data"
}
