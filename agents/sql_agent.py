"""
SQL 生成 Agent
将自然语言转换为 SQL 查询
"""
import json
from typing import Dict, Any, List
from llm_client import llm_client
from database import db_manager
from config import AGENT_CONFIG


class SQLAgent:
    """SQL 生成 Agent"""
    
    def __init__(self):
        self.config = AGENT_CONFIG["sql_agent"]
        
    def generate_sql(
        self, 
        user_query: str, 
        table_schema: Dict[str, Any],
        intent_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        根据用户查询生成 SQL
        
        Args:
            user_query: 用户的自然语言查询
            table_schema: 表结构信息
            intent_analysis: 意图分析结果
            
        Returns:
            生成的 SQL 及相关信息
        """
        schema_str = self._format_schema(table_schema)
        intent_str = ""
        if intent_analysis:
            intent_str = f"\n意图分析：\n{json.dumps(intent_analysis, ensure_ascii=False, indent=2)}"
            
        system_prompt = f"""你是一个专业的 SQL 生成专家。

根据用户的自然语言查询和数据库表结构，生成正确的 SQL 查询语句。

数据库表结构：
{schema_str}

要求：
1. 只生成 SELECT 查询语句（为了安全）
2. 使用正确的列名和表名
3. 合理使用聚合函数（SUM, AVG, COUNT, MAX, MIN等）
4. 正确使用 GROUP BY 和 ORDER BY
5. 添加适当的 LIMIT 防止返回过多数据
6. 使用清晰的别名

请以JSON格式返回：
{{
    "sql": "生成的SQL语句",
    "explanation": "SQL解释",
    "expected_columns": ["预期返回的列名"],
    "confidence": 0.95
}}"""

        prompt = f"""用户查询：{user_query}{intent_str}

请生成对应的 SQL 查询语句。"""

        result = llm_client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=self.config["temperature"]
        )
        
        # 验证 SQL
        if "sql" in result:
            validation = self._validate_sql(result["sql"])
            result["validation"] = validation
            
        return result
    
    def generate_multi_table_sql(
        self,
        user_query: str,
        tables_schema: List[Dict[str, Any]],
        relationships: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        生成多表关联查询
        
        Args:
            user_query: 用户查询
            tables_schema: 多个表的结构信息
            relationships: 表之间的关系
            
        Returns:
            生成的 SQL
        """
        schemas_str = "\n\n".join([
            self._format_schema(schema) for schema in tables_schema
        ])
        
        rel_str = ""
        if relationships:
            rel_str = f"\n\n表关系：\n{json.dumps(relationships, ensure_ascii=False, indent=2)}"
            
        system_prompt = f"""你是一个专业的 SQL 生成专家，擅长多表关联查询。

数据库表结构：
{schemas_str}{rel_str}

要求：
1. 正确使用 JOIN 语句关联多表
2. 明确指定表别名
3. 只生成 SELECT 查询
4. 优化查询性能

请以JSON格式返回生成的SQL。"""

        prompt = f"""用户查询：{user_query}

请生成多表关联的 SQL 查询语句。"""

        return llm_client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=self.config["temperature"]
        )
    
    def _format_schema(self, schema: Dict[str, Any]) -> str:
        """格式化表结构信息"""
        if "error" in schema:
            return f"表结构获取失败: {schema['error']}"
            
        table_name = schema.get("table_name", "unknown")
        columns = schema.get("columns", [])
        
        lines = [f"表名: {table_name}"]
        lines.append("列信息:")
        
        for col in columns:
            col_name = col.get("name", "")
            col_type = col.get("type", "")
            pk = " (主键)" if col.get("pk") else ""
            lines.append(f"  - {col_name}: {col_type}{pk}")
            
        # 添加样本数据
        sample_data = schema.get("sample_data", [])
        if sample_data:
            lines.append("\n样本数据:")
            for i, row in enumerate(sample_data[:3]):
                lines.append(f"  行{i+1}: {row}")
                
        return "\n".join(lines)
    
    def _validate_sql(self, sql: str) -> Dict[str, Any]:
        """验证 SQL 安全性"""
        sql_upper = sql.upper()
        
        # 检查危险操作
        dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE']
        found_dangerous = [kw for kw in dangerous_keywords if kw in sql_upper]
        
        if found_dangerous:
            return {
                "is_valid": False,
                "error": f"检测到危险操作: {', '.join(found_dangerous)}。只允许 SELECT 查询。"
            }
            
        # 基本语法检查
        if not sql.strip().upper().startswith('SELECT'):
            return {
                "is_valid": False,
                "error": "SQL 必须以 SELECT 开头"
            }
            
        return {
            "is_valid": True,
            "message": "SQL 验证通过"
        }
    
    def execute_sql(self, sql: str) -> Dict[str, Any]:
        """
        执行 SQL 查询
        
        Args:
            sql: SQL 语句
            
        Returns:
            查询结果
        """
        # 先验证
        validation = self._validate_sql(sql)
        if not validation["is_valid"]:
            return validation
            
        try:
            import pandas as pd
            df = db_manager.execute_query(sql)
            return {
                "success": True,
                "data": df.to_dict('records'),
                "columns": df.columns.tolist(),
                "row_count": len(df)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
