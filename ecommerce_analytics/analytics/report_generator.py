"""
报告生成模块
生成销售分析PDF报告
"""
import os
import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, ListFlowable, ListItem
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

from .analytics_engine import AnalyticsEngine
from .visualization import ChartGenerator


class PDFReportGenerator:
    """
    PDF报告生成器
    生成包含分析结果和图表的销售分析报告
    """
    
    def __init__(self, start_date=None, end_date=None):
        """
        初始化报告生成器
        :param start_date: 分析开始日期
        :param end_date: 分析结束日期
        """
        self.start_date = start_date
        self.end_date = end_date
        self.analytics = AnalyticsEngine(start_date, end_date)
        self.chart_generator = ChartGenerator()
        self.styles = self._create_styles()
        
    def _create_styles(self):
        """
        创建PDF样式
        """
        styles = getSampleStyleSheet()
        
        # 标题样式
        styles.add(ParagraphStyle(
            name='CustomTitle',
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # 副标题样式
        styles.add(ParagraphStyle(
            name='CustomSubtitle',
            fontSize=14,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=20,
            alignment=TA_CENTER
        ))
        
        # 章节标题样式
        styles.add(ParagraphStyle(
            name='SectionTitle',
            fontSize=16,
            textColor=colors.HexColor('#2980b9'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # 正文样式
        styles.add(ParagraphStyle(
            name='CustomBody',
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=10,
            alignment=TA_JUSTIFY,
            leading=14
        ))
        
        # 指标样式
        styles.add(ParagraphStyle(
            name='MetricLabel',
            fontSize=10,
            textColor=colors.HexColor('#7f8c8d'),
            alignment=TA_CENTER
        ))
        
        styles.add(ParagraphStyle(
            name='MetricValue',
            fontSize=18,
            textColor=colors.HexColor('#2980b9'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        return styles
    
    def _create_chart_image(self, chart_func, *args, **kwargs):
        """
        创建图表并保存为临时图片
        :param chart_func: 图表生成函数
        :return: 图片路径
        """
        img_data = chart_func(*args, **kwargs)
        # 将base64转换为图片文件
        import base64
        import tempfile
        img_bytes = base64.b64decode(img_data)
        
        # 使用系统临时目录
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f'chart_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
        with open(temp_path, 'wb') as f:
            f.write(img_bytes)
        
        return temp_path
    
    def _generate_summary_text(self, metrics):
        """
        生成分析总结文字
        """
        summary = []
        
        # 总体概况
        summary.append(f"本报告分析期间为 {self.start_date or '全部数据'} 至 {self.end_date or '全部数据'}。")
        summary.append(f"期间总销售额为 ¥{metrics['total_sales']:,.2f}，")
        summary.append(f"共产生 {metrics['total_orders']:,} 笔订单，")
        summary.append(f"销售商品 {metrics['total_quantity']:,} 件。")
        summary.append(f"独立购买用户 {metrics['unique_users']:,} 人，")
        summary.append(f"平均客单价为 ¥{metrics['avg_order_value']:,.2f}。")
        
        return " ".join(summary)
    
    def _generate_suggestions(self, data):
        """
        生成运营建议
        """
        suggestions = []
        metrics = data['overview']
        
        # 基于数据的建议
        if metrics['avg_order_value'] < 100:
            suggestions.append("• 客单价较低，建议推出满减活动或搭配销售，提升客单价。")
        elif metrics['avg_order_value'] > 500:
            suggestions.append("• 客单价表现良好，可考虑推出会员专享活动，提升用户忠诚度。")
        
        # 复购率建议
        repurchase_rate = data['user_analysis']['repurchase_rate']
        if repurchase_rate < 20:
            suggestions.append(f"• 复购率为 {repurchase_rate}%，偏低。建议加强用户关怀，推出复购优惠券。")
        else:
            suggestions.append(f"• 复购率为 {repurchase_rate}%，表现良好。可推出会员积分体系，进一步提升粘性。")
        
        # 时间分布建议
        hourly = data['time_analysis']['hourly']
        if hourly['hours']:
            peak_hour = hourly['hours'][hourly['sales'].index(max(hourly['sales']))]
            suggestions.append(f"• 销售高峰时段为 {peak_hour}:00，建议在该时段加大营销投放。")
        
        # 商品类别建议
        category = data['product_analysis']['category_sales']
        if category['categories']:
            top_category = category['categories'][0]
            suggestions.append(f"• '{top_category}' 类别销售表现最佳，建议加大该类别的库存和推广力度。")
        
        # 地域建议
        province = data['user_analysis']['province_distribution']
        if province['provinces']:
            top_province = province['provinces'][0]
            suggestions.append(f"• '{top_province}' 地区贡献最多销售额，可考虑在该地区开展本地化营销活动。")
        
        if not suggestions:
            suggestions.append("• 建议持续监控销售数据，及时调整运营策略。")
        
        return "\n".join(suggestions)
    
    def generate_report(self, output_path=None):
        """
        生成PDF报告
        :param output_path: 输出文件路径
        :return: 生成的文件路径
        """
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f'sales_report_{timestamp}.pdf'
        
        # 获取分析数据
        data = self.analytics.get_all_analytics()
        metrics = data['overview']
        
        # 创建PDF文档
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # 构建文档内容
        story = []
        
        # 1. 封面
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph("电商销售数据分析报告", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(
            f"报告周期: {self.start_date or '全部数据'} 至 {self.end_date or '全部数据'}",
            self.styles['CustomSubtitle']
        ))
        story.append(Paragraph(
            f"生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}",
            self.styles['CustomSubtitle']
        ))
        story.append(PageBreak())
        
        # 2. 核心指标概览
        story.append(Paragraph("一、核心指标概览", self.styles['SectionTitle']))
        
        # 创建指标表格
        metric_data = [
            ['指标', '数值'],
            ['总销售额', f"¥{metrics['total_sales']:,.2f}"],
            ['总订单数', f"{metrics['total_orders']:,}"],
            ['总销量', f"{metrics['total_quantity']:,}"],
            ['独立用户数', f"{metrics['unique_users']:,}"],
            ['平均客单价', f"¥{metrics['avg_order_value']:,.2f}"],
            ['平均件单价', f"¥{metrics['avg_order_value']/max(metrics['avg_quantity_per_order'], 1):,.2f}"],
            ['复购率', f"{data['user_analysis']['repurchase_rate']}%"],
        ]
        
        metric_table = Table(metric_data, colWidths=[3*inch, 3*inch])
        metric_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
        ]))
        story.append(metric_table)
        story.append(Spacer(1, 0.3*inch))
        
        # 3. 分析总结
        story.append(Paragraph("二、分析总结", self.styles['SectionTitle']))
        summary_text = self._generate_summary_text(metrics)
        story.append(Paragraph(summary_text, self.styles['CustomBody']))
        story.append(Spacer(1, 0.2*inch))
        
        # 4. 商品类别分析
        story.append(Paragraph("三、商品类别销售排行", self.styles['SectionTitle']))
        category = data['product_analysis']['category_sales']
        if category['categories']:
            cat_data = [['排名', '类别', '销售额', '销量']]
            for i, (cat, sales, qty) in enumerate(zip(
                category['categories'][:10], 
                category['sales'][:10],
                category['quantity'][:10]
            ), 1):
                cat_data.append([str(i), cat, f"¥{sales:,.2f}", f"{qty:,}"])
            
            cat_table = Table(cat_data, colWidths=[0.8*inch, 2.5*inch, 1.5*inch, 1.2*inch])
            cat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#e8f8f5')]),
            ]))
            story.append(cat_table)
        story.append(PageBreak())
        
        # 5. 地域分布分析
        story.append(Paragraph("四、地域销售分布", self.styles['SectionTitle']))
        province = data['user_analysis']['province_distribution']
        if province['provinces']:
            prov_data = [['排名', '省份', '销售额', '用户数']]
            for i, (prov, sales, users) in enumerate(zip(
                province['provinces'][:10],
                province['sales'][:10],
                province['users'][:10]
            ), 1):
                prov_data.append([str(i), prov, f"¥{sales:,.2f}", f"{users:,}"])
            
            prov_table = Table(prov_data, colWidths=[0.8*inch, 2.5*inch, 1.5*inch, 1.2*inch])
            prov_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fdedec')]),
            ]))
            story.append(prov_table)
        story.append(Spacer(1, 0.3*inch))
        
        # 6. 支付方式分析
        story.append(Paragraph("五、支付方式分析", self.styles['SectionTitle']))
        payment = data['transaction_analysis']['payment_methods']
        if payment['methods']:
            pay_data = [['支付方式', '销售额', '占比']]
            total_sales = sum(payment['sales'])
            for method, sales in zip(payment['methods'], payment['sales']):
                percentage = (sales / total_sales * 100) if total_sales > 0 else 0
                pay_data.append([method, f"¥{sales:,.2f}", f"{percentage:.1f}%"])
            
            pay_table = Table(pay_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
            pay_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5eef8')]),
            ]))
            story.append(pay_table)
        story.append(PageBreak())
        
        # 7. 运营建议
        story.append(Paragraph("六、运营建议", self.styles['SectionTitle']))
        suggestions = self._generate_suggestions(data)
        for suggestion in suggestions.split('\n'):
            story.append(Paragraph(suggestion, self.styles['CustomBody']))
        
        # 8. 页脚说明
        story.append(Spacer(1, 1*inch))
        story.append(Paragraph(
            "--- 本报告由电商销售数据分析系统自动生成 ---",
            ParagraphStyle(
                name='Footer',
                fontSize=9,
                textColor=colors.HexColor('#95a5a6'),
                alignment=TA_CENTER
            )
        ))
        
        # 生成PDF
        doc.build(story)
        
        return output_path
