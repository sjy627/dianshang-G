"""
数据分析引擎
提供多维度销售数据分析功能
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from django.db.models import Sum, Count, Avg, F, Q
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth
from .models import SalesData


class AnalyticsEngine:
    """
    销售数据分析引擎
    提供时间、商品、用户、交易等多维度分析
    """
    
    def __init__(self, start_date=None, end_date=None):
        """
        初始化分析引擎
        :param start_date: 分析开始日期
        :param end_date: 分析结束日期
        """
        self.start_date = start_date
        self.end_date = end_date
        self.df = None
        self._load_data()
    
    def _load_data(self):
        """
        从数据库加载数据到DataFrame
        """
        queryset = SalesData.objects.all()
        
        # 应用时间过滤
        if self.start_date:
            queryset = queryset.filter(order_time__date__gte=self.start_date)
        if self.end_date:
            queryset = queryset.filter(order_time__date__lte=self.end_date)
        
        # 只分析已完成的订单
        queryset = queryset.filter(order_status='completed')
        
        # 转换为DataFrame
        data = list(queryset.values(
            'order_id', 'user_id', 'product_category', 'product_name',
            'order_time', 'payment_amount', 'quantity', 
            'province', 'city', 'payment_method'
        ))
        
        if data:
            self.df = pd.DataFrame(data)
            self.df['order_time'] = pd.to_datetime(self.df['order_time'])
        else:
            self.df = pd.DataFrame()
    
    def get_overview_metrics(self):
        """
        获取核心概览指标
        :return: 指标字典
        """
        if self.df.empty:
            return {
                'total_sales': 0,
                'total_orders': 0,
                'total_quantity': 0,
                'unique_users': 0,
                'avg_order_value': 0,
                'avg_quantity_per_order': 0,
            }
        
        metrics = {
            'total_sales': float(self.df['payment_amount'].sum()),
            'total_orders': self.df['order_id'].nunique(),
            'total_quantity': int(self.df['quantity'].sum()),
            'unique_users': self.df['user_id'].nunique(),
            'avg_order_value': float(self.df['payment_amount'].mean()),
            'avg_quantity_per_order': float(self.df['quantity'].mean()),
        }
        
        return metrics
    
    # ==================== 时间维度分析 ====================
    
    def get_daily_trend(self):
        """
        获取日销售趋势
        :return: 日期、销售额、订单数列表
        """
        if self.df.empty:
            return {'dates': [], 'sales': [], 'orders': []}
        
        daily = self.df.groupby(self.df['order_time'].dt.date).agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        daily.columns = ['date', 'sales', 'orders']
        daily = daily.sort_values('date')
        
        return {
            'dates': daily['date'].astype(str).tolist(),
            'sales': daily['sales'].tolist(),
            'orders': daily['orders'].tolist()
        }
    
    def get_weekly_trend(self):
        """
        获取周销售趋势
        :return: 周、销售额、订单数列表
        """
        if self.df.empty:
            return {'weeks': [], 'sales': [], 'orders': []}
        
        self.df['week'] = self.df['order_time'].dt.to_period('W').astype(str)
        weekly = self.df.groupby('week').agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        weekly.columns = ['week', 'sales', 'orders']
        weekly = weekly.sort_values('week')
        
        return {
            'weeks': weekly['week'].tolist(),
            'sales': weekly['sales'].tolist(),
            'orders': weekly['orders'].tolist()
        }
    
    def get_monthly_trend(self):
        """
        获取月销售趋势
        :return: 月份、销售额、订单数列表
        """
        if self.df.empty:
            return {'months': [], 'sales': [], 'orders': []}
        
        self.df['month'] = self.df['order_time'].dt.to_period('M').astype(str)
        monthly = self.df.groupby('month').agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        monthly.columns = ['month', 'sales', 'orders']
        monthly = monthly.sort_values('month')
        
        return {
            'months': monthly['month'].tolist(),
            'sales': monthly['sales'].tolist(),
            'orders': monthly['orders'].tolist()
        }
    
    def get_hourly_distribution(self):
        """
        获取24小时分布（高峰时段分析）
        :return: 小时、销售额、订单数列表
        """
        if self.df.empty:
            return {'hours': list(range(24)), 'sales': [0]*24, 'orders': [0]*24}
        
        hourly = self.df.groupby(self.df['order_time'].dt.hour).agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        hourly.columns = ['hour', 'sales', 'orders']
        
        # 填充缺失的小时
        all_hours = pd.DataFrame({'hour': range(24)})
        hourly = all_hours.merge(hourly, on='hour', how='left').fillna(0)
        hourly = hourly.sort_values('hour')
        
        return {
            'hours': hourly['hour'].tolist(),
            'sales': hourly['sales'].tolist(),
            'orders': hourly['orders'].tolist()
        }
    
    def get_weekday_distribution(self):
        """
        获取星期分布
        :return: 星期、销售额、订单数列表
        """
        if self.df.empty:
            return {'weekdays': [], 'sales': [], 'orders': []}
        
        weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        
        self.df['weekday'] = self.df['order_time'].dt.weekday
        weekday = self.df.groupby('weekday').agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        weekday.columns = ['weekday', 'sales', 'orders']
        weekday['weekday_name'] = weekday['weekday'].apply(lambda x: weekday_names[x])
        weekday = weekday.sort_values('weekday')
        
        return {
            'weekdays': weekday['weekday_name'].tolist(),
            'sales': weekday['sales'].tolist(),
            'orders': weekday['orders'].tolist()
        }
    
    # ==================== 商品维度分析 ====================
    
    def get_category_sales(self, top_n=10):
        """
        获取商品类别销售排行
        :param top_n: 返回前N个类别
        :return: 类别、销售额、销量、订单数列表
        """
        if self.df.empty:
            return {'categories': [], 'sales': [], 'quantity': [], 'orders': []}
        
        category = self.df.groupby('product_category').agg({
            'payment_amount': 'sum',
            'quantity': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        category.columns = ['category', 'sales', 'quantity', 'orders']
        category = category.sort_values('sales', ascending=False).head(top_n)
        
        return {
            'categories': category['category'].tolist(),
            'sales': category['sales'].tolist(),
            'quantity': category['quantity'].tolist(),
            'orders': category['orders'].tolist()
        }
    
    def get_top_products(self, top_n=20):
        """
        获取热销商品排行
        :param top_n: 返回前N个商品
        :return: 商品信息列表
        """
        if self.df.empty:
            return []
        
        # 按商品名称分组（如果存在）
        if 'product_name' in self.df.columns and self.df['product_name'].notna().any():
            products = self.df.groupby(['product_name', 'product_category']).agg({
                'payment_amount': 'sum',
                'quantity': 'sum',
                'order_id': 'nunique'
            }).reset_index()
        else:
            products = self.df.groupby('product_category').agg({
                'payment_amount': 'sum',
                'quantity': 'sum',
                'order_id': 'nunique'
            }).reset_index()
            products['product_name'] = products['product_category']
        
        products.columns = ['product_name', 'category', 'sales', 'quantity', 'orders']
        products = products.sort_values('sales', ascending=False).head(top_n)
        
        return products.to_dict('records')
    
    def get_slow_moving_products(self, threshold=5):
        """
        获取滞销商品（销量低于阈值）
        :param threshold: 销量阈值
        :return: 滞销商品列表
        """
        if self.df.empty:
            return []
        
        products = self.df.groupby(['product_category']).agg({
            'payment_amount': 'sum',
            'quantity': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        products.columns = ['category', 'sales', 'quantity', 'orders']
        
        # 筛选滞销商品
        slow_moving = products[products['quantity'] < threshold]
        slow_moving = slow_moving.sort_values('quantity')
        
        return slow_moving.to_dict('records')
    
    # ==================== 用户维度分析 ====================
    
    def get_province_distribution(self, top_n=15):
        """
        获取省份消费分布
        :param top_n: 返回前N个省份
        :return: 省份、销售额、订单数、用户数列表
        """
        if self.df.empty:
            return {'provinces': [], 'sales': [], 'orders': [], 'users': []}
        
        province = self.df.groupby('province').agg({
            'payment_amount': 'sum',
            'order_id': 'nunique',
            'user_id': 'nunique'
        }).reset_index()
        province.columns = ['province', 'sales', 'orders', 'users']
        province = province.sort_values('sales', ascending=False).head(top_n)
        
        return {
            'provinces': province['province'].tolist(),
            'sales': province['sales'].tolist(),
            'orders': province['orders'].tolist(),
            'users': province['users'].tolist()
        }
    
    def get_user_value_distribution(self):
        """
        获取用户客单价分布
        :return: 客单价区间分布
        """
        if self.df.empty:
            return {'ranges': [], 'user_counts': []}
        
        # 计算每个用户的消费金额
        user_spending = self.df.groupby('user_id')['payment_amount'].sum()
        
        # 定义客单价区间
        bins = [0, 50, 100, 200, 500, 1000, 2000, 5000, float('inf')]
        labels = ['0-50', '50-100', '100-200', '200-500', '500-1000', '1000-2000', '2000-5000', '5000+']
        
        user_spending.hist(bins=bins)
        distribution = pd.cut(user_spending, bins=bins, labels=labels, right=False).value_counts().sort_index()
        
        return {
            'ranges': distribution.index.tolist(),
            'user_counts': distribution.values.tolist()
        }
    
    def get_user_purchase_frequency(self):
        """
        获取用户购买频次分布
        :return: 购买次数、用户数列表
        """
        if self.df.empty:
            return {'frequency': [], 'user_counts': []}
        
        # 计算每个用户的购买次数
        user_orders = self.df.groupby('user_id')['order_id'].nunique()
        
        # 统计频次分布
        freq_dist = user_orders.value_counts().sort_index()
        
        return {
            'frequency': freq_dist.index.tolist(),
            'user_counts': freq_dist.values.tolist()
        }
    
    def get_repurchase_rate(self):
        """
        计算复购率
        :return: 复购率百分比
        """
        if self.df.empty:
            return 0
        
        user_orders = self.df.groupby('user_id')['order_id'].nunique()
        total_users = len(user_orders)
        repurchase_users = len(user_orders[user_orders > 1])
        
        if total_users == 0:
            return 0
        
        return round((repurchase_users / total_users) * 100, 2)
    
    # ==================== 交易维度分析 ====================
    
    def get_payment_method_distribution(self):
        """
        获取支付方式占比
        :return: 支付方式、销售额、订单数列表
        """
        if self.df.empty:
            return {'methods': [], 'sales': [], 'orders': []}
        
        payment = self.df.groupby('payment_method').agg({
            'payment_amount': 'sum',
            'order_id': 'nunique'
        }).reset_index()
        payment.columns = ['method', 'sales', 'orders']
        payment = payment.sort_values('sales', ascending=False)
        
        return {
            'methods': payment['method'].tolist(),
            'sales': payment['sales'].tolist(),
            'orders': payment['orders'].tolist()
        }
    
    def get_order_conversion_metrics(self):
        """
        获取订单转化率相关指标
        :return: 转化率指标字典
        """
        # 这里简化处理，实际业务中需要结合访问数据
        # 返回基于现有数据的交易指标
        
        if self.df.empty:
            return {
                'completed_orders': 0,
                'avg_order_value': 0,
                'avg_items_per_order': 0,
            }
        
        return {
            'completed_orders': self.df['order_id'].nunique(),
            'avg_order_value': round(float(self.df['payment_amount'].mean()), 2),
            'avg_items_per_order': round(float(self.df['quantity'].mean()), 2),
        }
    
    def get_sales_by_price_range(self):
        """
        获取订单金额区间分布
        :return: 金额区间、订单数列表
        """
        if self.df.empty:
            return {'ranges': [], 'order_counts': []}
        
        # 计算每个订单的总金额
        order_amounts = self.df.groupby('order_id')['payment_amount'].sum()
        
        # 定义金额区间
        bins = [0, 50, 100, 200, 500, 1000, 2000, 5000, float('inf')]
        labels = ['0-50', '50-100', '100-200', '200-500', '500-1000', '1000-2000', '2000-5000', '5000+']
        
        distribution = pd.cut(order_amounts, bins=bins, labels=labels, right=False).value_counts().sort_index()
        
        return {
            'ranges': distribution.index.tolist(),
            'order_counts': distribution.values.tolist()
        }
    
    # ==================== 综合分析 ====================
    
    def get_all_analytics(self):
        """
        获取所有分析数据
        :return: 包含所有分析结果的字典
        """
        return {
            'overview': self.get_overview_metrics(),
            'time_analysis': {
                'daily': self.get_daily_trend(),
                'weekly': self.get_weekly_trend(),
                'monthly': self.get_monthly_trend(),
                'hourly': self.get_hourly_distribution(),
                'weekday': self.get_weekday_distribution(),
            },
            'product_analysis': {
                'category_sales': self.get_category_sales(),
                'top_products': self.get_top_products(),
                'slow_moving': self.get_slow_moving_products(),
            },
            'user_analysis': {
                'province_distribution': self.get_province_distribution(),
                'user_value_distribution': self.get_user_value_distribution(),
                'purchase_frequency': self.get_user_purchase_frequency(),
                'repurchase_rate': self.get_repurchase_rate(),
            },
            'transaction_analysis': {
                'payment_methods': self.get_payment_method_distribution(),
                'conversion_metrics': self.get_order_conversion_metrics(),
                'price_range_distribution': self.get_sales_by_price_range(),
            }
        }
