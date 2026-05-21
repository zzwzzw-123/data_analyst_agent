"""
数据库管理模块
支持 SQLite 和多种数据库连接
"""
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, text
from typing import Dict, List, Optional, Any, Union
import os


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "data/analytics.db"):
        self.db_path = db_path
        self.connection = None
        self.engine = None
        self._ensure_data_dir()
        
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
    def connect(self):
        """建立数据库连接"""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
        if self.engine is None:
            self.engine = create_engine(f"sqlite:///{self.db_path}")
        return self
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
            
    def execute_query(self, query: str, params: tuple = ()) -> pd.DataFrame:
        """
        执行 SQL 查询并返回 DataFrame
        
        Args:
            query: SQL 查询语句
            params: 查询参数
            
        Returns:
            查询结果的 DataFrame
        """
        self.connect()
        try:
            df = pd.read_sql_query(query, self.connection, params=params)
            return df
        except Exception as e:
            raise Exception(f"查询执行失败: {str(e)}")
    
    def execute_sql(self, sql: str, params: tuple = ()) -> Dict[str, Any]:
        """
        执行 SQL 语句（INSERT/UPDATE/DELETE）
        
        Args:
            sql: SQL 语句
            params: 语句参数
            
        Returns:
            执行结果信息
        """
        self.connect()
        try:
            cursor = self.connection.cursor()
            cursor.execute(sql, params)
            self.connection.commit()
            return {
                "success": True,
                "rowcount": cursor.rowcount,
                "lastrowid": cursor.lastrowid
            }
        except Exception as e:
            self.connection.rollback()
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_table_from_df(
        self, 
        df: pd.DataFrame, 
        table_name: str,
        if_exists: str = "replace"
    ):
        """
        从 DataFrame 创建数据表
        
        Args:
            df: 数据源 DataFrame
            table_name: 表名
            if_exists: 如果表存在时的处理方式
        """
        self.connect()
        df.to_sql(table_name, self.connection, if_exists=if_exists, index=False)
        
    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """
        获取表结构信息
        
        Args:
            table_name: 表名
            
        Returns:
            表结构信息字典
        """
        self.connect()
        try:
            # 获取列信息
            cursor = self.connection.cursor()
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            # 获取样本数据
            sample_df = self.execute_query(f"SELECT * FROM {table_name} LIMIT 5")
            
            # 获取统计信息
            stats_df = self.execute_query(f"""
                SELECT 
                    COUNT(*) as total_rows,
                    COUNT(DISTINCT rowid) as unique_rows
                FROM {table_name}
            """)
            
            return {
                "table_name": table_name,
                "columns": [
                    {
                        "name": col[1],
                        "type": col[2],
                        "notnull": col[3],
                        "default": col[4],
                        "pk": col[5]
                    }
                    for col in columns
                ],
                "sample_data": sample_df.to_dict('records'),
                "statistics": stats_df.to_dict('records')[0] if not stats_df.empty else {}
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_all_tables(self) -> List[str]:
        """获取所有表名"""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cursor.fetchall()]
    
    def get_database_summary(self) -> Dict[str, Any]:
        """获取数据库概览信息"""
        self.connect()
        tables = self.get_all_tables()
        
        summary = {
            "database_path": self.db_path,
            "total_tables": len(tables),
            "tables": []
        }
        
        for table in tables:
            schema = self.get_table_schema(table)
            summary["tables"].append({
                "name": table,
                "columns": len(schema.get("columns", [])),
                "rows": schema.get("statistics", {}).get("total_rows", 0)
            })
            
        return summary


# 全局数据库管理器实例
db_manager = DatabaseManager()
