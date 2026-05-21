"""
意图识别 Agent
分析用户查询意图，提取关键信息
"""
from typing import Dict, Any
from llm_client import llm_client
from config import AGENT_CONFIG


class IntentAgent:
    """意图识别 Agent"""
    
    def __init__(self):
        self.config = AGENT_CONFIG["intent_agent"]
        self.system_prompt = """你是一个专业的数据分析意图识别专家。

你的任务是分析用户的自然语言查询，识别其真实意图和关键要素。

请分析以下方面：
1. **查询类型**：描述性统计 / 趋势分析 / 对比分析 / 预测 / 异常检测 / 关联分析
2. **目标指标**：用户关注的核心指标（如销售额、用户数、转化率等）
3. **维度**：分析维度（如时间、地区、产品类别等）
4. **筛选条件**：时间范围、特定类别等过滤条件
5. **输出形式**：表格 / 图表 / 文字报告 / 综合
6. **复杂度**：简单查询 / 多步分析 / 深度挖掘

请以JSON格式返回分析结果，包含以下字段：
- query_type: 查询类型
- target_metrics: 目标指标列表
- dimensions: 分析维度列表
- filters: 筛选条件对象
- output_format: 期望输出形式
- complexity: 复杂度评估
- keywords: 提取的关键词
- confidence: 置信度(0-1)
- reasoning: 分析推理过程
"""
    
    def analyze(self, user_query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        分析用户查询意图
        
        Args:
            user_query: 用户的自然语言查询
            context: 可选的上下文信息
            
        Returns:
            意图分析结果
        """
        context_str = ""
        if context:
            context_str = f"\n上下文信息：\n{context}"
            
        prompt = f"""请分析以下用户查询的意图：

用户查询：{user_query}{context_str}

请详细分析用户的真实需求，并返回结构化的意图分析结果。"""

        result = llm_client.generate_json(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=self.config["temperature"]
        )
        
        # 添加原始查询
        if "error" not in result:
            result["original_query"] = user_query
            
        return result
    
    def classify_query_type(self, user_query: str) -> str:
        """
        快速分类查询类型
        
        Args:
            user_query: 用户查询
            
        Returns:
            查询类型标签
        """
        query_lower = user_query.lower()
        
        # 简单的规则分类
        if any(word in query_lower for word in ["趋势", "走势", "变化", "增长", "下降", "预测", "forecast"]):
            return "trend_analysis"
        elif any(word in query_lower for word in ["对比", "比较", "vs", "versus", "差异"]):
            return "comparison"
        elif any(word in query_lower for word in ["分布", "占比", "比例", "结构"]):
            return "distribution"
        elif any(word in query_lower for word in ["相关", "关联", "correlation"]):
            return "correlation"
        elif any(word in query_lower for word in ["异常", "异常值", "outlier"]):
            return "anomaly_detection"
        elif any(word in query_lower for word in ["最高", "最低", "最大", "最小", "top", "排名"]):
            return "ranking"
        else:
            return "descriptive"
    
    def extract_entities(self, user_query: str) -> Dict[str, Any]:
        """
        提取查询中的实体信息
        
        Args:
            user_query: 用户查询
            
        Returns:
            提取的实体
        """
        prompt = f"""从以下查询中提取关键实体：

查询：{user_query}

请提取：
1. 时间实体（如"最近3个月"、"2023年"、"Q1"等）
2. 指标实体（如"销售额"、"用户数"、"转化率"等）
3. 维度实体（如"按地区"、"按产品"等）
4. 筛选条件（如"大于100万"、"华东地区"等）

以JSON格式返回。"""

        system = "你是一个实体提取专家。请从文本中提取结构化信息。"
        return llm_client.generate_json(prompt, system, temperature=0.2)
