"""
Agent 协调器
协调多个 Agent 协作完成数据分析任务
"""
import json
import os
from typing import Dict, Any, List, Optional
import pandas as pd

from .intent_agent import IntentAgent
from .sql_agent import SQLAgent
from .python_agent import PythonAgent
from .visualization_agent import VisualizationAgent
from .insight_agent import InsightAgent
from database import db_manager


class AgentCoordinator:
    """Agent 协调器"""
    
    def __init__(self):
        self.intent_agent = IntentAgent()
        self.sql_agent = SQLAgent()
        self.python_agent = PythonAgent()
        self.viz_agent = VisualizationAgent()
        self.insight_agent = InsightAgent()
        
    def analyze(
        self,
        user_query: str,
        table_name: str = None,
        generate_charts: bool = True,
        generate_report: bool = True
    ) -> Dict[str, Any]:
        """
        执行完整的数据分析流程
        
        Args:
            user_query: 用户的自然语言查询
            table_name: 指定数据表名（可选）
            generate_charts: 是否生成图表
            generate_report: 是否生成报告
            
        Returns:
            完整的分析结果
        """
        result = {
            "success": False,
            "query": user_query,
            "steps": [],
            "data": None,
            "charts": [],
            "insights": None,
            "report": None
        }
        
        try:
            # Step 1: 意图识别
            print("🔍 步骤1: 识别查询意图...")
            intent_analysis = self.intent_agent.analyze(user_query)
            result["steps"].append({
                "step": "intent_analysis",
                "status": "success",
                "result": intent_analysis
            })
            
            # 如果没有指定表名，尝试从意图中提取或使用默认表
            if not table_name:
                tables = db_manager.get_all_tables()
                if tables:
                    table_name = tables[0]  # 使用第一个表
                else:
                    raise Exception("数据库中没有可用的表")
                    
            # Step 2: 获取表结构
            print(f"📊 步骤2: 获取表 {table_name} 结构...")
            table_schema = db_manager.get_table_schema(table_name)
            result["steps"].append({
                "step": "get_schema",
                "status": "success",
                "result": table_schema
            })
            
            # Step 3: 生成并执行 SQL
            print("📝 步骤3: 生成 SQL 查询...")
            sql_result = self.sql_agent.generate_sql(
                user_query=user_query,
                table_schema=table_schema,
                intent_analysis=intent_analysis
            )
            
            if "error" in sql_result and "sql" not in sql_result:
                result["steps"].append({
                    "step": "generate_sql",
                    "status": "failed",
                    "error": sql_result.get("error", "SQL生成失败")
                })
                return result
                
            result["steps"].append({
                "step": "generate_sql",
                "status": "success",
                "result": sql_result
            })
            
            # 执行 SQL
            print("⚡ 步骤4: 执行查询...")
            sql = sql_result.get("sql", "")
            query_result = self.sql_agent.execute_sql(sql)
            
            if not query_result.get("success"):
                result["steps"].append({
                    "step": "execute_sql",
                    "status": "failed",
                    "error": query_result.get("error", "查询执行失败")
                })
                return result
                
            result["steps"].append({
                "step": "execute_sql",
                "status": "success",
                "result": query_result
            })
            
            # 转换为 DataFrame
            df = pd.DataFrame(query_result["data"])
            result["data"] = query_result["data"]
            result["columns"] = query_result["columns"]
            result["row_count"] = query_result["row_count"]
            
            # Step 4: 统计分析
            print("📈 步骤5: 执行统计分析...")
            try:
                stats_result = self.python_agent.generate_statistical_analysis(df)
                result["steps"].append({
                    "step": "statistical_analysis",
                    "status": "success",
                    "result": stats_result
                })
                result["statistics"] = stats_result
            except Exception as e:
                result["steps"].append({
                    "step": "statistical_analysis",
                    "status": "warning",
                    "error": str(e)
                })
                
            # Step 5: 生成图表
            if generate_charts and not df.empty:
                print("📊 步骤6: 生成可视化图表...")
                charts_info = self._generate_charts(
                    df, user_query, intent_analysis, table_schema
                )
                result["charts"] = charts_info
                result["steps"].append({
                    "step": "generate_charts",
                    "status": "success" if charts_info else "skipped",
                    "charts_count": len(charts_info)
                })
                
            # Step 6: 生成洞察
            print("💡 步骤7: 生成数据洞察...")
            data_summary = {
                "row_count": len(df),
                "columns": df.columns.tolist(),
                "sample": df.head(3).to_dict('records') if not df.empty else []
            }
            
            analysis_results = {
                "query_result": query_result,
                "statistics": result.get("statistics", {})
            }
            
            insights = self.insight_agent.generate_insights(
                user_query=user_query,
                data_summary=data_summary,
                analysis_results=analysis_results,
                intent_analysis=intent_analysis
            )
            
            result["insights"] = insights
            result["steps"].append({
                "step": "generate_insights",
                "status": "success",
                "result": insights
            })
            
            # Step 7: 生成报告
            if generate_report:
                print("📄 步骤8: 生成分析报告...")
                chart_paths = [c["filepath"] for c in result["charts"] if c.get("success")]
                report_result = self.insight_agent.generate_report(
                    user_query=user_query,
                    query_result=query_result,
                    analysis_results=analysis_results,
                    insights=insights,
                    charts=chart_paths
                )
                result["report"] = report_result
                result["steps"].append({
                    "step": "generate_report",
                    "status": "success",
                    "filepath": report_result.get("filepath")
                })
                
            result["success"] = True
            print("✅ 分析完成!")
            
        except Exception as e:
            result["success"] = False
            result["error"] = str(e)
            result["steps"].append({
                "step": "error",
                "status": "failed",
                "error": str(e)
            })
            print(f"❌ 分析失败: {str(e)}")
            
        return result
    
    def _generate_charts(
        self,
        df: pd.DataFrame,
        user_query: str,
        intent_analysis: Dict[str, Any],
        table_schema: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        生成图表
        
        Args:
            df: 数据
            user_query: 用户查询
            intent_analysis: 意图分析
            table_schema: 表结构
            
        Returns:
            图表信息列表
        """
        charts = []
        
        # 获取图表推荐
        data_info = {
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.astype(str).to_dict(),
            "shape": df.shape,
            "sample": df.head(3).to_dict('records')
        }
        
        recommendations = self.viz_agent.recommend_charts(
            user_query=user_query,
            data_info=data_info,
            intent_analysis=intent_analysis
        )
        
        if "error" in recommendations:
            return charts
            
        # 生成推荐的图表
        recommended = recommendations.get("recommended_charts", [])
        
        for i, config in enumerate(recommended[:3]):  # 最多生成3个图表
            try:
                chart_type = config.get("chart_type", "bar")
                x_column = config.get("x_column")
                y_column = config.get("y_column")
                title = config.get("title", f"图表 {i+1}")
                
                # 检查列是否存在
                if x_column and x_column not in df.columns:
                    continue
                if y_column and y_column not in df.columns:
                    continue
                    
                chart_result = self.viz_agent.create_chart(
                    df=df,
                    chart_type=chart_type,
                    x_column=x_column,
                    y_column=y_column,
                    title=title
                )
                
                charts.append(chart_result)
                
            except Exception as e:
                charts.append({
                    "success": False,
                    "error": str(e)
                })
                
        return charts
    
    def quick_analysis(self, user_query: str, table_name: str = None) -> str:
        """
        快速分析，返回简洁结果
        
        Args:
            user_query: 用户查询
            table_name: 表名
            
        Returns:
            分析结果文本
        """
        result = self.analyze(
            user_query=user_query,
            table_name=table_name,
            generate_charts=False,
            generate_report=False
        )
        
        if not result.get("success"):
            return f"分析失败: {result.get('error', '未知错误')}"
            
        # 构建简洁回复
        response = f"## 分析结果\n\n"
        response += f"**查询**: {user_query}\n\n"
        
        # 数据概览
        response += f"**数据行数**: {result.get('row_count', 0)}\n"
        response += f"**数据列**: {', '.join(result.get('columns', []))}\n\n"
        
        # 关键洞察
        insights = result.get("insights", {})
        key_findings = insights.get("key_findings", [])
        if key_findings:
            response += "**关键发现**:\n"
            for finding in key_findings:
                response += f"- {finding}\n"
            response += "\n"
            
        # 建议
        recommendations = insights.get("recommendations", [])
        if recommendations:
            response += "**建议**:\n"
            for rec in recommendations[:3]:
                response += f"- {rec.get('action', '')}\n"
                
        return response
