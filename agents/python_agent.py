"""
Python 分析 Agent
生成 Python 代码进行数据分析
"""
import json
import pandas as pd
import numpy as np
from typing import Dict, Any, List
from llm_client import llm_client
from config import AGENT_CONFIG


class PythonAgent:
    """Python 分析 Agent"""
    
    def __init__(self):
        self.config = AGENT_CONFIG["python_agent"]
        
    def generate_analysis_code(
        self,
        user_query: str,
        data_info: Dict[str, Any],
        intent_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        生成数据分析 Python 代码
        
        Args:
            user_query: 用户查询
            data_info: 数据信息（列名、类型等）
            intent_analysis: 意图分析结果
            
        Returns:
            生成的代码及说明
        """
        intent_str = ""
        if intent_analysis:
            intent_str = f"\n意图分析：\n{json.dumps(intent_analysis, ensure_ascii=False, indent=2)}"
            
        system_prompt = """你是一个专业的 Python 数据分析专家。

根据用户查询和数据信息，生成用于数据分析的 Python 代码。

可用库：pandas, numpy, scipy, sklearn

要求：
1. 代码必须完整可运行
2. 包含必要的注释
3. 处理数据缺失和异常值
4. 返回清晰的分析结果
5. 使用 df 作为输入 DataFrame 的变量名

代码模板：
```python
import pandas as pd
import numpy as np
from scipy import stats

def analyze_data(df):
    '''
    数据分析函数
    
    Args:
        df: 输入数据DataFrame
        
    Returns:
        分析结果字典
    '''
    results = {}
    
    # 数据预处理
    
    # 分析逻辑
    
    return results
```

请以JSON格式返回：
{
    "code": "完整的Python代码",
    "explanation": "代码说明",
    "required_packages": ["需要的包"],
    "expected_output": "预期输出格式"
}"""

        prompt = f"""用户查询：{user_query}

数据信息：
{json.dumps(data_info, ensure_ascii=False, indent=2)}{intent_str}

请生成数据分析代码。"""

        return llm_client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=self.config["temperature"]
        )
    
    def generate_statistical_analysis(
        self,
        df: pd.DataFrame,
        analysis_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """
        执行统计分析
        
        Args:
            df: 输入数据
            analysis_type: 分析类型
            
        Returns:
            统计分析结果
        """
        results = {
            "basic_stats": {},
            "distributions": {},
            "correlations": {},
            "outliers": {}
        }
        
        # 基础统计
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if numeric_cols:
            results["basic_stats"] = df[numeric_cols].describe().to_dict()
            
        # 分布分析
        for col in numeric_cols[:5]:  # 限制列数
            data = df[col].dropna()
            if len(data) > 0:
                # 正态性检验
                if len(data) >= 3:
                    try:
                        statistic, p_value = stats.normaltest(data)
                        results["distributions"][col] = {
                            "normality_test": {
                                "statistic": float(statistic),
                                "p_value": float(p_value),
                                "is_normal": p_value > 0.05
                            },
                            "skewness": float(data.skew()),
                            "kurtosis": float(data.kurtosis())
                        }
                    except:
                        pass
                        
        # 相关性分析
        if len(numeric_cols) > 1:
            corr_matrix = df[numeric_cols].corr()
            results["correlations"] = {
                "matrix": corr_matrix.to_dict(),
                "high_correlations": []
            }
            
            # 找出高相关性
            for i in range(len(numeric_cols)):
                for j in range(i+1, len(numeric_cols)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.7:
                        results["correlations"]["high_correlations"].append({
                            "col1": numeric_cols[i],
                            "col2": numeric_cols[j],
                            "correlation": float(corr_val)
                        })
                        
        # 异常值检测
        for col in numeric_cols[:5]:
            data = df[col].dropna()
            if len(data) > 0:
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                outliers = data[(data < (Q1 - 1.5 * IQR)) | (data > (Q3 + 1.5 * IQR))]
                
                results["outliers"][col] = {
                    "count": len(outliers),
                    "percentage": len(outliers) / len(data) * 100,
                    "bounds": {
                        "lower": float(Q1 - 1.5 * IQR),
                        "upper": float(Q3 + 1.5 * IQR)
                    }
                }
                
        return results
    
    def execute_code(self, code: str, df: pd.DataFrame = None) -> Dict[str, Any]:
        """
        安全执行生成的代码
        
        Args:
            code: Python 代码
            df: 输入数据
            
        Returns:
            执行结果
        """
        # 创建安全的执行环境
        safe_globals = {
            "pd": pd,
            "np": np,
            "df": df,
            "__builtins__": {
                "len": len,
                "range": range,
                "enumerate": enumerate,
                "zip": zip,
                "dict": dict,
                "list": list,
                "tuple": tuple,
                "set": set,
                "str": str,
                "int": int,
                "float": float,
                "bool": bool,
                "print": print,
                "sum": sum,
                "min": min,
                "max": max,
                "abs": abs,
                "round": round,
                "sorted": sorted,
            }
        }
        
        try:
            exec(code, safe_globals)
            
            # 尝试调用 analyze_data 函数
            if "analyze_data" in safe_globals:
                result = safe_globals["analyze_data"](df)
                return {
                    "success": True,
                    "result": result
                }
            else:
                return {
                    "success": True,
                    "message": "代码执行成功",
                    "globals": {k: str(v) for k, v in safe_globals.items() if k not in ["pd", "np", "df", "__builtins__"]}
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }


# 导入 scipy
from scipy import stats
