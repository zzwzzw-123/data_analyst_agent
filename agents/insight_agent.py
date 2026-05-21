"""
洞察报告 Agent
生成数据洞察和业务建议
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List
from llm_client import llm_client
from config import AGENT_CONFIG, OUTPUT_CONFIG


class InsightAgent:
    """洞察报告 Agent"""
    
    def __init__(self):
        self.config = AGENT_CONFIG["insight_agent"]
        os.makedirs(OUTPUT_CONFIG["reports_dir"], exist_ok=True)
        
    def generate_insights(
        self,
        user_query: str,
        data_summary: Dict[str, Any],
        analysis_results: Dict[str, Any],
        intent_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        生成数据洞察
        
        Args:
            user_query: 用户查询
            data_summary: 数据摘要
            analysis_results: 分析结果
            intent_analysis: 意图分析
            
        Returns:
            洞察结果
        """
        intent_str = ""
        if intent_analysis:
            intent_str = f"\n意图分析：\n{json.dumps(intent_analysis, ensure_ascii=False, indent=2)}"
            
        system_prompt = """你是一个专业的数据洞察和业务分析专家。

根据数据分析结果，生成深入的洞察和业务建议。

请从以下维度进行分析：
1. **关键发现**：数据揭示的核心信息和模式
2. **趋势分析**：时间序列趋势、增长/下降模式
3. **异常识别**：异常值、异常模式及其可能原因
4. **对比洞察**：不同类别/组间的差异和原因
5. **业务建议**：基于数据的具体、可执行的建议
6. **风险评估**：潜在风险和注意事项
7. **行动优先级**：建议的行动按重要性排序

请以JSON格式返回：
{
    "key_findings": ["关键发现1", "关键发现2", ...],
    "trends": {
        "description": "趋势描述",
        "insights": ["洞察1", "洞察2"]
    },
    "anomalies": [
        {
            "description": "异常描述",
            "possible_causes": ["可能原因1", "可能原因2"],
            "severity": "high/medium/low"
        }
    ],
    "comparisons": {
        "description": "对比分析",
        "insights": ["洞察1", "洞察2"]
    },
    "recommendations": [
        {
            "action": "建议行动",
            "rationale": "依据",
            "expected_impact": "预期效果",
            "priority": "high/medium/low"
        }
    ],
    "risks": ["风险1", "风险2"],
    "confidence": 0.85,
    "reasoning": "分析推理过程"
}"""

        prompt = f"""用户查询：{user_query}

数据摘要：
{json.dumps(data_summary, ensure_ascii=False, indent=2)}

分析结果：
{json.dumps(analysis_results, ensure_ascii=False, indent=2)}{intent_str}

请生成深入的数据洞察和业务建议。"""

        return llm_client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=self.config["temperature"]
        )
    
    def generate_report(
        self,
        user_query: str,
        query_result: Dict[str, Any],
        analysis_results: Dict[str, Any],
        insights: Dict[str, Any],
        charts: List[str] = None
    ) -> Dict[str, Any]:
        """
        生成完整的分析报告
        
        Args:
            user_query: 用户查询
            query_result: 查询结果
            analysis_results: 分析结果
            insights: 洞察结果
            charts: 图表文件路径列表
            
        Returns:
            报告信息
        """
        timestamp = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        
        report = f"""# 数据分析报告

**生成时间**: {timestamp}  
**查询内容**: {user_query}

---

## 1. 执行摘要

{insights.get('reasoning', '基于数据分析生成以下洞察。')}

### 关键发现

"""
        
        key_findings = insights.get('key_findings', [])
        for i, finding in enumerate(key_findings, 1):
            report += f"{i}. {finding}\n"
            
        report += "\n---\n\n## 2. 数据概览\n\n"
        
        # 添加数据概览
        if 'data' in query_result:
            row_count = query_result.get('row_count', 0)
            columns = query_result.get('columns', [])
            report += f"- **数据行数**: {row_count}\n"
            report += f"- **数据列**: {', '.join(columns)}\n\n"
            
        report += "\n---\n\n## 3. 详细分析\n\n"
        
        # 趋势分析
        if 'trends' in insights and insights['trends']:
            report += "### 3.1 趋势分析\n\n"
            trends = insights['trends']
            report += f"{trends.get('description', '')}\n\n"
            for insight in trends.get('insights', []):
                report += f"- {insight}\n"
            report += "\n"
            
        # 异常分析
        anomalies = insights.get('anomalies', [])
        if anomalies:
            report += "### 3.2 异常识别\n\n"
            for anomaly in anomalies:
                report += f"**{anomaly.get('description', '')}** (严重程度: {anomaly.get('severity', 'medium')})\n\n"
                report += "可能原因:\n"
                for cause in anomaly.get('possible_causes', []):
                    report += f"- {cause}\n"
                report += "\n"
                
        # 对比分析
        if 'comparisons' in insights and insights['comparisons']:
            report += "### 3.3 对比分析\n\n"
            comparisons = insights['comparisons']
            report += f"{comparisons.get('description', '')}\n\n"
            for insight in comparisons.get('insights', []):
                report += f"- {insight}\n"
            report += "\n"
            
        report += "\n---\n\n## 4. 业务建议\n\n"
        
        recommendations = insights.get('recommendations', [])
        if recommendations:
            # 按优先级排序
            priority_order = {'high': 0, 'medium': 1, 'low': 2}
            sorted_recommendations = sorted(
                recommendations,
                key=lambda x: priority_order.get(x.get('priority', 'medium'), 1)
            )
            
            for i, rec in enumerate(sorted_recommendations, 1):
                priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(rec.get('priority'), "⚪")
                report += f"### {i}. {priority_emoji} {rec.get('action', '')}\n\n"
                report += f"**依据**: {rec.get('rationale', '')}\n\n"
                report += f"**预期效果**: {rec.get('expected_impact', '')}\n\n"
                report += f"**优先级**: {rec.get('priority', 'medium').upper()}\n\n"
        else:
            report += "暂无具体建议。\n\n"
            
        # 风险评估
        risks = insights.get('risks', [])
        if risks:
            report += "\n---\n\n## 5. 风险评估\n\n"
            for risk in risks:
                report += f"- ⚠️ {risk}\n"
                
        # 图表附录
        if charts:
            report += "\n---\n\n## 6. 可视化图表\n\n"
            for chart_path in charts:
                chart_name = os.path.basename(chart_path)
                report += f"- {chart_name}\n"
                
        report += "\n\n---\n\n*报告由 AI 数据分析师 Agent 自动生成*\n"
        report += f"*置信度: {insights.get('confidence', 0.8) * 100:.0f}%*"
        
        # 保存报告
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(OUTPUT_CONFIG["reports_dir"], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
            
        return {
            "success": True,
            "filepath": filepath,
            "filename": filename,
            "content": report
        }
    
    def generate_quick_summary(self, data: Dict[str, Any]) -> str:
        """
        生成快速摘要
        
        Args:
            data: 数据信息
            
        Returns:
            摘要文本
        """
        prompt = f"""请为以下数据生成一段简洁的摘要（100字以内）：

{json.dumps(data, ensure_ascii=False, indent=2)}

要求：
1. 突出关键数字和趋势
2. 语言简洁明了
3. 适合快速阅读"""

        return llm_client.generate_text(
            prompt=prompt,
            system_prompt="你是一个数据摘要专家。",
            temperature=0.3
        )
