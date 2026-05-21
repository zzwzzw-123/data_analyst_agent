"""
可视化 Agent
生成数据可视化图表
"""
import json
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # 非交互式后端
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List, Optional
from llm_client import llm_client
from config import AGENT_CONFIG, VIZ_CONFIG, OUTPUT_CONFIG


class VisualizationAgent:
    """可视化 Agent"""
    
    def __init__(self):
        self.config = AGENT_CONFIG["viz_agent"]
        self.style = VIZ_CONFIG["default_style"]
        self.color_palette = VIZ_CONFIG["color_palette"]
        self.figsize = VIZ_CONFIG["figure_size"]
        self.dpi = VIZ_CONFIG["dpi"]
        
        # 设置样式
        try:
            plt.style.use(self.style)
        except:
            plt.style.use('default')
        sns.set_palette(self.color_palette)
        
        # 确保输出目录存在
        os.makedirs(OUTPUT_CONFIG["charts_dir"], exist_ok=True)
        
    def recommend_charts(
        self,
        user_query: str,
        data_info: Dict[str, Any],
        intent_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        推荐合适的图表类型
        
        Args:
            user_query: 用户查询
            data_info: 数据信息
            intent_analysis: 意图分析
            
        Returns:
            图表推荐
        """
        intent_str = ""
        if intent_analysis:
            intent_str = f"\n意图分析：\n{json.dumps(intent_analysis, ensure_ascii=False, indent=2)}"
            
        system_prompt = """你是一个数据可视化专家。

根据用户查询和数据特征，推荐最适合的图表类型。

可选图表类型：
- line: 折线图（趋势、时间序列）
- bar: 柱状图（对比、排名）
- horizontal_bar: 水平柱状图（类别较多时）
- pie: 饼图（占比、构成）
- scatter: 散点图（相关性、分布）
- heatmap: 热力图（矩阵、相关性）
- area: 面积图（累积趋势）
- box: 箱线图（分布、异常值）
- histogram: 直方图（数据分布）

请以JSON格式返回：
{
    "recommended_charts": [
        {
            "chart_type": "图表类型",
            "reason": "推荐理由",
            "priority": 1,
            "x_column": "X轴列",
            "y_column": "Y轴列",
            "title": "建议标题"
        }
    ],
    "color_scheme": "建议配色方案",
    "layout": "布局建议"
}"""

        prompt = f"""用户查询：{user_query}

数据信息：
{json.dumps(data_info, ensure_ascii=False, indent=2)}{intent_str}

请推荐合适的图表类型。"""

        return llm_client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=self.config["temperature"]
        )
    
    def create_chart(
        self,
        df: pd.DataFrame,
        chart_type: str,
        x_column: str,
        y_column: Optional[str] = None,
        title: str = "",
        filename: str = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        创建图表
        
        Args:
            df: 数据
            chart_type: 图表类型
            x_column: X轴列
            y_column: Y轴列
            title: 标题
            filename: 保存文件名
            **kwargs: 其他参数
            
        Returns:
            图表信息
        """
        if filename is None:
            filename = f"chart_{chart_type}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.png"
            
        filepath = os.path.join(OUTPUT_CONFIG["charts_dir"], filename)
        
        try:
            fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
            
            if chart_type == "line":
                self._create_line_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "bar":
                self._create_bar_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "horizontal_bar":
                self._create_horizontal_bar_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "pie":
                self._create_pie_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "scatter":
                self._create_scatter_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "heatmap":
                self._create_heatmap(df, title, ax, **kwargs)
            elif chart_type == "histogram":
                self._create_histogram(df, x_column, title, ax, **kwargs)
            elif chart_type == "box":
                self._create_box_chart(df, x_column, y_column, title, ax, **kwargs)
            elif chart_type == "area":
                self._create_area_chart(df, x_column, y_column, title, ax, **kwargs)
            else:
                return {"error": f"不支持的图表类型: {chart_type}"}
            
            plt.tight_layout()
            plt.savefig(filepath, bbox_inches='tight', dpi=self.dpi)
            plt.close()
            
            return {
                "success": True,
                "filepath": filepath,
                "filename": filename,
                "chart_type": chart_type,
                "title": title
            }
            
        except Exception as e:
            plt.close()
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_line_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建折线图"""
        if y_column:
            ax.plot(df[x_column], df[y_column], marker='o', linewidth=2)
            ax.set_ylabel(y_column)
        else:
            ax.plot(df[x_column], marker='o', linewidth=2)
        ax.set_xlabel(x_column)
        ax.set_title(title or f"{y_column or 'Value'} by {x_column}")
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
    def _create_bar_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建柱状图"""
        colors = sns.color_palette(self.color_palette, len(df))
        ax.bar(df[x_column].astype(str), df[y_column], color=colors)
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)
        ax.set_title(title or f"{y_column} by {x_column}")
        plt.xticks(rotation=45, ha='right')
        
    def _create_horizontal_bar_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建水平柱状图"""
        colors = sns.color_palette(self.color_palette, len(df))
        ax.barh(df[x_column].astype(str), df[y_column], color=colors)
        ax.set_xlabel(y_column)
        ax.set_ylabel(x_column)
        ax.set_title(title or f"{y_column} by {x_column}")
        
    def _create_pie_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建饼图"""
        colors = sns.color_palette(self.color_palette, len(df))
        wedges, texts, autotexts = ax.pie(
            df[y_column], 
            labels=df[x_column],
            autopct='%1.1f%%',
            colors=colors,
            startangle=90
        )
        ax.set_title(title or f"{y_column} Distribution")
        
    def _create_scatter_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建散点图"""
        color_column = kwargs.get('color_column')
        size_column = kwargs.get('size_column')
        
        if color_column and color_column in df.columns:
            scatter = ax.scatter(
                df[x_column], 
                df[y_column],
                c=df[color_column],
                s=df[size_column] if size_column and size_column in df.columns else 50,
                alpha=0.6,
                cmap='viridis'
            )
            plt.colorbar(scatter, ax=ax, label=color_column)
        else:
            ax.scatter(df[x_column], df[y_column], alpha=0.6, s=50)
            
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)
        ax.set_title(title or f"{y_column} vs {x_column}")
        ax.grid(True, alpha=0.3)
        
    def _create_heatmap(self, df, title, ax, **kwargs):
        """创建热力图"""
        # 假设 df 已经是透视表或相关性矩阵
        sns.heatmap(df, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax)
        ax.set_title(title or "Heatmap")
        
    def _create_histogram(self, df, x_column, title, ax, **kwargs):
        """创建直方图"""
        bins = kwargs.get('bins', 20)
        ax.hist(df[x_column].dropna(), bins=bins, alpha=0.7, edgecolor='black')
        ax.set_xlabel(x_column)
        ax.set_ylabel('Frequency')
        ax.set_title(title or f"Distribution of {x_column}")
        ax.grid(True, alpha=0.3, axis='y')
        
    def _create_box_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建箱线图"""
        if x_column and y_column:
            df.boxplot(column=y_column, by=x_column, ax=ax)
            ax.set_title(title or f"{y_column} by {x_column}")
        else:
            ax.boxplot(df[x_column].dropna())
            ax.set_title(title or f"Box Plot of {x_column}")
            ax.set_ylabel(x_column)
            
    def _create_area_chart(self, df, x_column, y_column, title, ax, **kwargs):
        """创建面积图"""
        if y_column:
            ax.fill_between(df[x_column], df[y_column], alpha=0.5)
            ax.plot(df[x_column], df[y_column], linewidth=2)
            ax.set_ylabel(y_column)
        else:
            ax.fill_between(df[x_column], alpha=0.5)
        ax.set_xlabel(x_column)
        ax.set_title(title or f"{y_column or 'Value'} Trend")
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
    
    def create_dashboard(
        self,
        df: pd.DataFrame,
        charts_config: List[Dict[str, Any]],
        dashboard_title: str = "数据分析看板"
    ) -> Dict[str, Any]:
        """
        创建组合图表看板
        
        Args:
            df: 数据
            charts_config: 图表配置列表
            dashboard_title: 看板标题
            
        Returns:
            看板信息
        """
        n_charts = len(charts_config)
        if n_charts == 0:
            return {"error": "没有图表配置"}
            
        # 计算布局
        n_cols = min(2, n_charts)
        n_rows = (n_charts + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(self.figsize[0]*n_cols, self.figsize[1]*n_rows), dpi=self.dpi)
        if n_charts == 1:
            axes = [axes]
        else:
            axes = axes.flatten() if n_rows > 1 else axes
            
        created_charts = []
        
        for i, config in enumerate(charts_config):
            if i >= len(axes):
                break
                
            try:
                chart_type = config.get("chart_type", "bar")
                x_column = config.get("x_column")
                y_column = config.get("y_column")
                title = config.get("title", f"Chart {i+1}")
                
                if chart_type == "line":
                    self._create_line_chart(df, x_column, y_column, title, axes[i])
                elif chart_type == "bar":
                    self._create_bar_chart(df, x_column, y_column, title, axes[i])
                elif chart_type == "pie":
                    self._create_pie_chart(df, x_column, y_column, title, axes[i])
                elif chart_type == "scatter":
                    self._create_scatter_chart(df, x_column, y_column, title, axes[i])
                    
                created_charts.append({"index": i, "type": chart_type, "title": title})
                
            except Exception as e:
                created_charts.append({"index": i, "error": str(e)})
                
        # 隐藏多余的子图
        for i in range(n_charts, len(axes)):
            axes[i].axis('off')
            
        fig.suptitle(dashboard_title, fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        filename = f"dashboard_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(OUTPUT_CONFIG["charts_dir"], filename)
        plt.savefig(filepath, bbox_inches='tight', dpi=self.dpi)
        plt.close()
        
        return {
            "success": True,
            "filepath": filepath,
            "filename": filename,
            "charts": created_charts,
            "title": dashboard_title
        }
