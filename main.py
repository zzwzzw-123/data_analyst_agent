"""
数据分析师 Agent - 主程序入口

使用示例:
    python main.py "最近3个月的销售额趋势如何？"
    python main.py --interactive
    python main.py --demo
"""
import argparse
import json
import os
import sys
from typing import Optional

from agents.coordinator import AgentCoordinator
from data_generator import setup_database, get_sample_queries
from database import db_manager


def print_banner():
    """打印欢迎信息"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║           🤖 AI 数据分析师 Agent                          ║
    ║                                                           ║
    ║   自然语言 → SQL → 可视化 → 洞察报告                      ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_result(result: dict):
    """打印分析结果"""
    print("\n" + "="*60)
    print("📊 分析结果")
    print("="*60)
    
    if not result.get('success'):
        print(f"❌ 分析失败: {result.get('error', '未知错误')}")
        return
    
    # 查询信息
    print(f"\n📝 查询: {result.get('query', '')}")
    
    # 数据概览
    print(f"\n📈 数据概览:")
    print(f"   - 返回行数: {result.get('row_count', 0)}")
    print(f"   - 数据列: {', '.join(result.get('columns', []))}")
    
    # 关键洞察
    insights = result.get('insights', {})
    key_findings = insights.get('key_findings', [])
    if key_findings:
        print(f"\n💡 关键发现:")
        for i, finding in enumerate(key_findings[:5], 1):
            print(f"   {i}. {finding}")
    
    # 业务建议
    recommendations = insights.get('recommendations', [])
    if recommendations:
        print(f"\n🎯 业务建议:")
        for i, rec in enumerate(recommendations[:3], 1):
            priority = rec.get('priority', 'medium')
            emoji = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}.get(priority, '⚪')
            print(f"   {i}. {emoji} {rec.get('action', '')}")
            print(f"      依据: {rec.get('rationale', '')}")
    
    # 生成的图表
    charts = result.get('charts', [])
    successful_charts = [c for c in charts if c.get('success')]
    if successful_charts:
        print(f"\n📊 生成的图表:")
        for chart in successful_charts:
            print(f"   ✓ {chart.get('title', '')}: {chart.get('filepath', '')}")
    
    # 报告文件
    report = result.get('report', {})
    if report and report.get('filepath'):
        print(f"\n📄 完整报告: {report.get('filepath', '')}")
    
    print("\n" + "="*60)


def interactive_mode(coordinator: AgentCoordinator):
    """交互式模式"""
    print("\n💬 交互式模式 (输入 'quit' 或 'exit' 退出)")
    print("-" * 60)
    
    while True:
        try:
            user_input = input("\n🤔 请输入您的问题: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见!")
                break
            
            if not user_input:
                continue
            
            # 执行分析
            result = coordinator.analyze(user_input)
            print_result(result)
            
        except KeyboardInterrupt:
            print("\n\n👋 再见!")
            break
        except Exception as e:
            print(f"\n❌ 错误: {str(e)}")


def demo_mode(coordinator: AgentCoordinator):
    """演示模式"""
    print("\n🎬 演示模式")
    print("-" * 60)
    
    # 获取示例查询
    sample_queries = get_sample_queries()
    
    print("\n可用的示例数据表:")
    for i, item in enumerate(sample_queries, 1):
        print(f"  {i}. {item['table']} ({len(item['queries'])} 个示例查询)")
    
    # 选择表
    while True:
        try:
            choice = input("\n请选择数据表 (1-3) 或输入 'all' 运行所有: ").strip()
            
            if choice.lower() == 'all':
                selected = sample_queries
            else:
                idx = int(choice) - 1
                if 0 <= idx < len(sample_queries):
                    selected = [sample_queries[idx]]
                else:
                    print("无效选择，请重试")
                    continue
            break
        except ValueError:
            print("请输入数字或 'all'")
    
    # 运行示例查询
    for item in selected:
        table_name = item['table']
        queries = item['queries']
        
        print(f"\n{'='*60}")
        print(f"📊 数据表: {table_name}")
        print(f"{'='*60}")
        
        for i, query in enumerate(queries, 1):
            print(f"\n{'-'*60}")
            print(f"示例 {i}/{len(queries)}: {query}")
            print(f"{'-'*60}")
            
            result = coordinator.analyze(query, table_name=table_name)
            print_result(result)
            
            if i < len(queries):
                input("\n按 Enter 继续下一个示例...")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='AI 数据分析师 Agent - 自然语言数据分析',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py "最近3个月的销售额趋势如何？"
  python main.py --interactive
  python main.py --demo
  python main.py --setup
        """
    )
    
    parser.add_argument(
        'query',
        nargs='?',
        help='自然语言查询（例如："最近3个月的销售额趋势"）'
    )
    parser.add_argument(
        '-t', '--table',
        help='指定数据表名'
    )
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='进入交互式模式'
    )
    parser.add_argument(
        '-d', '--demo',
        action='store_true',
        help='运行演示模式'
    )
    parser.add_argument(
        '-s', '--setup',
        action='store_true',
        help='初始化示例数据库'
    )
    parser.add_argument(
        '--no-charts',
        action='store_true',
        help='不生成图表'
    )
    parser.add_argument(
        '--no-report',
        action='store_true',
        help='不生成报告'
    )
    
    args = parser.parse_args()
    
    # 打印欢迎信息
    print_banner()
    
    # 初始化数据库
    if args.setup or not os.path.exists('data/analytics.db'):
        print("🗄️  正在初始化数据库...")
        setup_database()
        print()
    
    # 创建协调器
    coordinator = AgentCoordinator()
    
    # 根据参数执行相应模式
    if args.interactive:
        interactive_mode(coordinator)
    elif args.demo:
        demo_mode(coordinator)
    elif args.query:
        # 单次查询模式
        result = coordinator.analyze(
            user_query=args.query,
            table_name=args.table,
            generate_charts=not args.no_charts,
            generate_report=not args.no_report
        )
        print_result(result)
    else:
        # 没有参数，进入交互式模式
        print("\n💡 提示: 使用 --help 查看所有选项")
        print("\n正在进入交互式模式...")
        interactive_mode(coordinator)


if __name__ == '__main__':
    main()
