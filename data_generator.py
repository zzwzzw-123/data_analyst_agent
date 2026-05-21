"""
示例数据生成器
生成用于测试的示例数据
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from database import db_manager


def generate_sales_data(n_records=1000) -> pd.DataFrame:
    """
    生成销售数据
    
    Args:
        n_records: 记录数
        
    Returns:
        销售数据 DataFrame
    """
    # 设置随机种子保证可重复性
    np.random.seed(42)
    random.seed(42)
    
    # 生成日期范围（过去2年）
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    dates = [start_date + timedelta(days=random.randint(0, 730)) for _ in range(n_records)]
    
    # 产品类别
    categories = ['电子产品', '服装', '食品', '家居', '图书', '运动户外', '美妆']
    
    # 地区
    regions = ['华东', '华南', '华北', '华中', '西南', '西北', '东北']
    
    # 销售渠道
    channels = ['线上', '线下', '移动端', '小程序']
    
    # 客户类型
    customer_types = ['新客户', '老客户', 'VIP客户']
    
    data = {
        'order_id': [f'ORD{str(i).zfill(6)}' for i in range(1, n_records + 1)],
        'order_date': dates,
        'product_category': [random.choice(categories) for _ in range(n_records)],
        'region': [random.choice(regions) for _ in range(n_records)],
        'sales_channel': [random.choice(channels) for _ in range(n_records)],
        'customer_type': [random.choice(customer_types) for _ in range(n_records)],
        'quantity': np.random.randint(1, 20, n_records),
        'unit_price': np.round(np.random.uniform(10, 1000, n_records), 2),
        'discount_rate': np.round(np.random.uniform(0, 0.3, n_records), 2),
    }
    
    df = pd.DataFrame(data)
    
    # 计算销售额和利润
    df['revenue'] = df['quantity'] * df['unit_price'] * (1 - df['discount_rate'])
    df['cost'] = df['quantity'] * df['unit_price'] * np.random.uniform(0.4, 0.7, n_records)
    df['profit'] = df['revenue'] - df['cost']
    
    # 添加一些季节性趋势
    df['month'] = df['order_date'].dt.month
    seasonal_multiplier = df['month'].map({
        1: 0.8, 2: 0.7, 3: 0.9, 4: 1.0, 5: 1.1, 6: 1.2,
        7: 1.0, 8: 0.9, 9: 1.1, 10: 1.0, 11: 1.3, 12: 1.4
    })
    df['revenue'] = df['revenue'] * seasonal_multiplier
    df['profit'] = df['profit'] * seasonal_multiplier
    
    # 四舍五入
    df['revenue'] = df['revenue'].round(2)
    df['cost'] = df['cost'].round(2)
    df['profit'] = df['profit'].round(2)
    
    # 格式化日期
    df['order_date'] = df['order_date'].dt.strftime('%Y-%m-%d')
    
    return df


def generate_user_behavior_data(n_records=2000) -> pd.DataFrame:
    """
    生成用户行为数据
    
    Args:
        n_records: 记录数
        
    Returns:
        用户行为数据 DataFrame
    """
    np.random.seed(42)
    random.seed(42)
    
    # 用户ID池
    user_ids = [f'USER{str(i).zfill(5)}' for i in range(1, 501)]
    
    # 行为类型
    actions = ['浏览', '搜索', '点击', '加入购物车', '购买', '收藏', '分享']
    action_weights = [40, 20, 15, 10, 5, 7, 3]
    
    # 页面类型
    pages = ['首页', '商品详情', '分类页', '购物车', '结算页', '个人中心', '搜索结果']
    
    # 设备类型
    devices = ['iOS', 'Android', 'Windows', 'Mac', 'iPad']
    
    # 生成日期（过去30天）
    end_date = datetime.now()
    dates = [end_date - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23)) 
             for _ in range(n_records)]
    
    data = {
        'log_id': [f'LOG{str(i).zfill(7)}' for i in range(1, n_records + 1)],
        'timestamp': dates,
        'user_id': [random.choice(user_ids) for _ in range(n_records)],
        'action': random.choices(actions, weights=action_weights, k=n_records),
        'page': [random.choice(pages) for _ in range(n_records)],
        'device': [random.choice(devices) for _ in range(n_records)],
        'session_duration': np.random.exponential(300, n_records).astype(int),  # 秒
    }
    
    df = pd.DataFrame(data)
    df['timestamp'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    return df


def generate_inventory_data() -> pd.DataFrame:
    """
    生成库存数据
    
    Returns:
        库存数据 DataFrame
    """
    np.random.seed(42)
    
    # 产品列表
    products = [
        {'sku': 'SKU001', 'name': 'iPhone 15 Pro', 'category': '电子产品'},
        {'sku': 'SKU002', 'name': 'MacBook Air', 'category': '电子产品'},
        {'sku': 'SKU003', 'name': 'Nike运动鞋', 'category': '运动户外'},
        {'sku': 'SKU004', 'name': 'Adidas卫衣', 'category': '服装'},
        {'sku': 'SKU005', 'name': '有机大米5kg', 'category': '食品'},
        {'sku': 'SKU006', 'name': '进口牛奶1L', 'category': '食品'},
        {'sku': 'SKU007', 'name': '智能扫地机器人', 'category': '家居'},
        {'sku': 'SKU008', 'name': '空气净化器', 'category': '家居'},
        {'sku': 'SKU009', 'name': 'Python编程入门', 'category': '图书'},
        {'sku': 'SKU010', 'name': '数据分析实战', 'category': '图书'},
        {'sku': 'SKU011', 'name': '瑜伽垫', 'category': '运动户外'},
        {'sku': 'SKU012', 'name': '哑铃套装', 'category': '运动户外'},
        {'sku': 'SKU013', 'name': '面膜套装', 'category': '美妆'},
        {'sku': 'SKU014', 'name': '口红礼盒', 'category': '美妆'},
        {'sku': 'SKU015', 'name': '羽绒服', 'category': '服装'},
    ]
    
    warehouses = ['北京仓', '上海仓', '广州仓', '成都仓', '武汉仓']
    
    data = []
    for product in products:
        for warehouse in warehouses:
            stock = np.random.randint(0, 500)
            data.append({
                'sku': product['sku'],
                'product_name': product['name'],
                'category': product['category'],
                'warehouse': warehouse,
                'stock_quantity': stock,
                'safety_stock': np.random.randint(20, 100),
                'reorder_point': np.random.randint(30, 150),
                'unit_cost': np.round(np.random.uniform(10, 500), 2),
                'last_updated': datetime.now().strftime('%Y-%m-%d')
            })
    
    return pd.DataFrame(data)


def setup_database():
    """
    设置示例数据库
    """
    print("🗄️  正在初始化示例数据库...")
    
    # 生成数据
    sales_df = generate_sales_data(1000)
    behavior_df = generate_user_behavior_data(2000)
    inventory_df = generate_inventory_data()
    
    # 创建表
    db_manager.create_table_from_df(sales_df, 'sales', if_exists='replace')
    print(f"  ✓ 销售数据表: {len(sales_df)} 条记录")
    
    db_manager.create_table_from_df(behavior_df, 'user_behavior', if_exists='replace')
    print(f"  ✓ 用户行为表: {len(behavior_df)} 条记录")
    
    db_manager.create_table_from_df(inventory_df, 'inventory', if_exists='replace')
    print(f"  ✓ 库存表: {len(inventory_df)} 条记录")
    
    print("✅ 数据库初始化完成!")
    
    return {
        'sales': sales_df,
        'user_behavior': behavior_df,
        'inventory': inventory_df
    }


def get_sample_queries() -> list:
    """
    获取示例查询
    
    Returns:
        示例查询列表
    """
    return [
        {
            'table': 'sales',
            'queries': [
                '最近3个月的销售额趋势如何？',
                '各产品类别的销售额占比是多少？',
                '哪个地区的销售额最高？',
                '线上和线下渠道的销售额对比',
                'VIP客户的平均订单金额是多少？',
                '销售额排名前10的产品类别'
            ]
        },
        {
            'table': 'user_behavior',
            'queries': [
                '用户最活跃的时间段是什么时候？',
                '各种行为的占比分布',
                '不同设备的用户使用情况',
                '用户行为转化漏斗分析',
                '平均会话时长是多少？'
            ]
        },
        {
            'table': 'inventory',
            'queries': [
                '哪些产品库存低于安全库存？',
                '各仓库的库存分布情况',
                '库存价值最高的产品',
                '需要补货的产品列表'
            ]
        }
    ]


if __name__ == '__main__':
    # 测试数据生成
    setup_database()
    
    # 打印数据库摘要
    summary = db_manager.get_database_summary()
    print("\n📊 数据库概览:")
    print(f"  表数量: {summary['total_tables']}")
    for table in summary['tables']:
        print(f"  - {table['name']}: {table['rows']} 行, {table['columns']} 列")
