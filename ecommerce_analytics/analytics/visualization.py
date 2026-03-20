"""
数据可视化模块
提供图表生成功能，支持matplotlib、seaborn、plotly
"""
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import io
import base64
from datetime import datetime

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置seaborn样式
sns.set_style("whitegrid")
sns.set_palette("husl")


class ChartGenerator:
    """
    图表生成器类
    生成各种类型的数据可视化图表
    """
    
    def __init__(self):
        self.colors = ['#4e79a7', '#f28e2c', '#e15759', '#76b7b2', '#59a14f', 
                       '#edc949', '#af7aa1', '#ff9da7', '#9c755f', '#bab0ab']
    
    def _fig_to_base64(self, fig):
        """
        将matplotlib图表转换为base64编码
        :param fig: matplotlib图表对象
        :return: base64编码的PNG图片
        """
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        buf.close()
        plt.close(fig)
        return img_base64
    
    def _plotly_to_json(self, fig):
        """
        将plotly图表转换为JSON
        :param fig: plotly图表对象
        :return: JSON字符串
        """
        return fig.to_json()
    
    # ==================== Matplotlib/Seaborn 图表 ====================
    
    def create_line_chart(self, x_data, y_data, title, x_label='', y_label='', 
                         secondary_y=None, secondary_label=''):
        """
        创建折线图
        :param x_data: X轴数据
        :param y_data: Y轴数据（主）
        :param title: 图表标题
        :param x_label: X轴标签
        :param y_label: Y轴标签
        :param secondary_y: 次Y轴数据
        :param secondary_label: 次Y轴标签
        :return: base64编码的图片
        """
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        # 主Y轴
        color1 = self.colors[0]
        ax1.set_xlabel(x_label, fontsize=12)
        ax1.set_ylabel(y_label, color=color1, fontsize=12)
        ax1.plot(x_data, y_data, color=color1, marker='o', linewidth=2, markersize=4)
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.grid(True, alpha=0.3)
        
        # 次Y轴
        if secondary_y:
            ax2 = ax1.twinx()
            color2 = self.colors[1]
            ax2.set_ylabel(secondary_label, color=color2, fontsize=12)
            ax2.plot(x_data, secondary_y, color=color2, marker='s', linewidth=2, markersize=4)
            ax2.tick_params(axis='y', labelcolor=color2)
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_bar_chart(self, categories, values, title, x_label='', y_label='',
                        horizontal=False, color=None):
        """
        创建柱状图
        :param categories: 类别数据
        :param values: 数值数据
        :param title: 图表标题
        :param x_label: X轴标签
        :param y_label: Y轴标签
        :param horizontal: 是否水平显示
        :param color: 颜色
        :return: base64编码的图片
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        if color is None:
            color = self.colors[0]
        
        if horizontal:
            bars = ax.barh(categories, values, color=color, alpha=0.8)
            ax.set_xlabel(y_label, fontsize=12)
            ax.set_ylabel(x_label, fontsize=12)
            
            # 添加数值标签
            for i, (bar, val) in enumerate(zip(bars, values)):
                ax.text(val, i, f' {val:,.0f}', va='center', fontsize=9)
        else:
            bars = ax.bar(categories, values, color=color, alpha=0.8)
            ax.set_xlabel(x_label, fontsize=12)
            ax.set_ylabel(y_label, fontsize=12)
            
            # 添加数值标签
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:,.0f}', ha='center', va='bottom', fontsize=9)
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_pie_chart(self, labels, values, title):
        """
        创建饼图
        :param labels: 标签列表
        :param values: 数值列表
        :param title: 图表标题
        :return: base64编码的图片
        """
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 计算百分比
        total = sum(values)
        percentages = [v/total*100 for v in values]
        
        # 突出显示最大的扇区
        explode = [0.05 if p == max(percentages) else 0 for p in percentages]
        
        wedges, texts, autotexts = ax.pie(
            values, labels=labels, autopct='%1.1f%%',
            colors=self.colors[:len(labels)], explode=explode,
            shadow=True, startangle=90
        )
        
        # 设置字体大小
        for text in texts:
            text.set_fontsize(10)
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.axis('equal')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_heatmap(self, data_matrix, x_labels, y_labels, title):
        """
        创建热力图
        :param data_matrix: 数据矩阵
        :param x_labels: X轴标签
        :param y_labels: Y轴标签
        :param title: 图表标题
        :return: base64编码的图片
        """
        fig, ax = plt.subplots(figsize=(12, 8))
        
        sns.heatmap(data_matrix, annot=True, fmt='.0f', cmap='YlOrRd',
                   xticklabels=x_labels, yticklabels=y_labels,
                   cbar_kws={'label': '销售额'}, ax=ax)
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('')
        plt.ylabel('')
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    def create_dual_axis_chart(self, x_data, y1_data, y2_data, title,
                               y1_label='', y2_label='', y1_color=None, y2_color=None):
        """
        创建双Y轴图表
        :param x_data: X轴数据
        :param y1_data: 左Y轴数据
        :param y2_data: 右Y轴数据
        :param title: 图表标题
        :param y1_label: 左Y轴标签
        :param y2_label: 右Y轴标签
        :param y1_color: 左Y轴颜色
        :param y2_color: 右Y轴颜色
        :return: base64编码的图片
        """
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        if y1_color is None:
            y1_color = self.colors[0]
        if y2_color is None:
            y2_color = self.colors[1]
        
        # 左Y轴 - 柱状图
        ax1.bar(x_data, y1_data, color=y1_color, alpha=0.7, label=y1_label)
        ax1.set_xlabel('')
        ax1.set_ylabel(y1_label, color=y1_color, fontsize=12)
        ax1.tick_params(axis='y', labelcolor=y1_color)
        
        # 右Y轴 - 折线图
        ax2 = ax1.twinx()
        ax2.plot(x_data, y2_data, color=y2_color, marker='o', 
                linewidth=2, markersize=6, label=y2_label)
        ax2.set_ylabel(y2_label, color=y2_color, fontsize=12)
        ax2.tick_params(axis='y', labelcolor=y2_color)
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        
        # 添加图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.tight_layout()
        
        return self._fig_to_base64(fig)
    
    # ==================== Plotly 交互式图表 ====================
    
    def create_plotly_line_chart(self, x_data, y_data, title, x_label='', y_label=''):
        """
        创建Plotly折线图
        :return: Plotly JSON
        """
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=x_data, y=y_data,
            mode='lines+markers',
            name=y_label,
            line=dict(color=self.colors[0], width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=18)),
            xaxis_title=x_label,
            yaxis_title=y_label,
            template='plotly_white',
            hovermode='x unified'
        )
        
        return self._plotly_to_json(fig)
    
    def create_plotly_bar_chart(self, categories, values, title, x_label='', y_label=''):
        """
        创建Plotly柱状图
        :return: Plotly JSON
        """
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=categories,
            y=values,
            marker_color=self.colors[:len(categories)],
            text=[f'{v:,.0f}' for v in values],
            textposition='outside'
        ))
        
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=18)),
            xaxis_title=x_label,
            yaxis_title=y_label,
            template='plotly_white',
            xaxis_tickangle=-45
        )
        
        return self._plotly_to_json(fig)
    
    def create_plotly_pie_chart(self, labels, values, title):
        """
        创建Plotly饼图
        :return: Plotly JSON
        """
        fig = go.Figure()
        
        fig.add_trace(go.Pie(
            labels=labels,
            values=values,
            hole=0.4,
            marker_colors=self.colors[:len(labels)],
            textinfo='label+percent',
            textposition='outside'
        ))
        
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=18)),
            template='plotly_white',
            showlegend=True
        )
        
        return self._plotly_to_json(fig)
    
    def create_plotly_heatmap(self, data_matrix, x_labels, y_labels, title):
        """
        创建Plotly热力图
        :return: Plotly JSON
        """
        fig = go.Figure(data=go.Heatmap(
            z=data_matrix,
            x=x_labels,
            y=y_labels,
            colorscale='YlOrRd',
            text=data_matrix,
            texttemplate='%{text:.0f}',
            textfont={'size': 10}
        ))
        
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=18)),
            template='plotly_white',
            xaxis_tickangle=-45
        )
        
        return self._plotly_to_json(fig)
    
    # ==================== 专用图表生成方法 ====================
    
    def create_sales_trend_chart(self, dates, sales, orders, title='销售趋势分析'):
        """
        创建销售趋势图（双Y轴）
        """
        return self.create_line_chart(
            dates, sales, title,
            x_label='日期', y_label='销售额（元）',
            secondary_y=orders, secondary_label='订单数'
        )
    
    def create_category_ranking_chart(self, categories, sales, title='商品类别销售排行'):
        """
        创建类别排行图
        """
        return self.create_bar_chart(
            categories, sales, title,
            x_label='商品类别', y_label='销售额（元）',
            horizontal=True
        )
    
    def create_payment_pie_chart(self, methods, sales, title='支付方式占比'):
        """
        创建支付方式饼图
        """
        return self.create_pie_chart(methods, sales, title)
    
    def create_province_heatmap(self, provinces, sales, title='省份销售热力图'):
        """
        创建省份销售热力图
        """
        # 将数据转换为矩阵形式（这里简化为单行热力图）
        data_matrix = np.array([sales])
        return self.create_heatmap(data_matrix, provinces, ['销售额'], title)
    
    def create_hourly_distribution_chart(self, hours, sales, orders, title='24小时销售分布'):
        """
        创建24小时分布图
        """
        return self.create_dual_axis_chart(
            [f'{h}:00' for h in hours], sales, orders, title,
            y1_label='销售额（元）', y2_label='订单数'
        )


class DashboardCharts:
    """
    仪表盘图表生成器
    生成完整的分析仪表盘所需的所有图表
    """
    
    def __init__(self, analytics_data):
        """
        :param analytics_data: 分析引擎返回的数据字典
        """
        self.data = analytics_data
        self.generator = ChartGenerator()
    
    def generate_all_charts(self):
        """
        生成所有图表
        :return: 图表字典
        """
        charts = {}
        
        # 1. 时间趋势图
        daily = self.data['time_analysis']['daily']
        if daily['dates']:
            charts['daily_trend'] = self.generator.create_sales_trend_chart(
                daily['dates'], daily['sales'], daily['orders']
            )
        
        # 2. 类别排行图
        category = self.data['product_analysis']['category_sales']
        if category['categories']:
            charts['category_ranking'] = self.generator.create_category_ranking_chart(
                category['categories'], category['sales']
            )
        
        # 3. 支付方式饼图
        payment = self.data['transaction_analysis']['payment_methods']
        if payment['methods']:
            charts['payment_pie'] = self.generator.create_payment_pie_chart(
                payment['methods'], payment['sales']
            )
        
        # 4. 24小时分布图
        hourly = self.data['time_analysis']['hourly']
        if hourly['hours']:
            charts['hourly_distribution'] = self.generator.create_hourly_distribution_chart(
                hourly['hours'], hourly['sales'], hourly['orders']
            )
        
        # 5. 省份分布图（取前10）
        province = self.data['user_analysis']['province_distribution']
        if province['provinces']:
            charts['province_chart'] = self.generator.create_bar_chart(
                province['provinces'][:10], 
                province['sales'][:10],
                '省份销售排行（Top 10）',
                horizontal=True
            )
        
        # 6. 星期分布图
        weekday = self.data['time_analysis']['weekday']
        if weekday['weekdays']:
            charts['weekday_chart'] = self.generator.create_bar_chart(
                weekday['weekdays'], weekday['sales'],
                '星期销售分布',
                x_label='星期', y_label='销售额（元）'
            )
        
        return charts
