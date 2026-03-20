"""
销售数据模型定义
定义电商销售数据的存储结构
"""
from django.db import models
from django.utils import timezone


class SalesData(models.Model):
    """
    销售数据模型
    存储每一条销售订单的详细信息
    """
    
    # 订单基本信息
    order_id = models.CharField(
        max_length=100, 
        verbose_name='订单号',
        help_text='订单唯一标识'
    )
    user_id = models.CharField(
        max_length=100, 
        verbose_name='用户ID',
        help_text='购买用户的唯一标识'
    )
    
    # 商品信息
    product_category = models.CharField(
        max_length=100, 
        verbose_name='商品类别',
        help_text='商品所属类别，如：电子产品、服装、食品等'
    )
    product_name = models.CharField(
        max_length=200, 
        verbose_name='商品名称',
        blank=True,
        null=True,
        help_text='商品具体名称'
    )
    
    # 交易信息
    order_time = models.DateTimeField(
        verbose_name='下单时间',
        help_text='用户下单的具体时间'
    )
    payment_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        verbose_name='支付金额',
        help_text='订单实际支付金额（元）'
    )
    quantity = models.IntegerField(
        verbose_name='销量',
        default=1,
        help_text='购买商品数量'
    )
    
    # 地域信息
    province = models.CharField(
        max_length=50, 
        verbose_name='省份',
        help_text='用户所在省份'
    )
    city = models.CharField(
        max_length=50, 
        verbose_name='城市',
        blank=True,
        null=True,
        help_text='用户所在城市'
    )
    
    # 支付信息
    payment_method = models.CharField(
        max_length=50, 
        verbose_name='支付方式',
        help_text='支付方式，如：支付宝、微信支付、银行卡等'
    )
    
    # 订单状态
    ORDER_STATUS_CHOICES = [
        ('completed', '已完成'),
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('shipped', '已发货'),
        ('cancelled', '已取消'),
        ('refunded', '已退款'),
    ]
    order_status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='completed',
        verbose_name='订单状态'
    )
    
    # 元数据
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='创建时间'
    )
    updated_at = models.DateTimeField(
        auto_now=True, 
        verbose_name='更新时间'
    )
    
    class Meta:
        verbose_name = '销售数据'
        verbose_name_plural = '销售数据'
        ordering = ['-order_time']
        indexes = [
            models.Index(fields=['order_id']),
            models.Index(fields=['user_id']),
            models.Index(fields=['product_category']),
            models.Index(fields=['order_time']),
            models.Index(fields=['province']),
            models.Index(fields=['payment_method']),
        ]
    
    def __str__(self):
        return f"{self.order_id} - {self.product_category} - ¥{self.payment_amount}"
    
    @property
    def unit_price(self):
        """计算商品单价"""
        if self.quantity > 0:
            return self.payment_amount / self.quantity
        return 0


class DataUpload(models.Model):
    """
    数据上传记录模型
    记录每次数据上传的信息
    """
    
    file_name = models.CharField(
        max_length=255, 
        verbose_name='文件名'
    )
    file_path = models.FileField(
        upload_to='uploads/%Y/%m/%d/', 
        verbose_name='文件路径'
    )
    file_size = models.IntegerField(
        verbose_name='文件大小（字节）'
    )
    record_count = models.IntegerField(
        verbose_name='导入记录数',
        default=0
    )
    success_count = models.IntegerField(
        verbose_name='成功导入数',
        default=0
    )
    error_count = models.IntegerField(
        verbose_name='导入失败数',
        default=0
    )
    error_message = models.TextField(
        verbose_name='错误信息',
        blank=True,
        null=True
    )
    
    UPLOAD_STATUS_CHOICES = [
        ('pending', '处理中'),
        ('success', '成功'),
        ('partial', '部分成功'),
        ('failed', '失败'),
    ]
    status = models.CharField(
        max_length=20,
        choices=UPLOAD_STATUS_CHOICES,
        default='pending',
        verbose_name='上传状态'
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='上传时间'
    )
    processed_at = models.DateTimeField(
        verbose_name='处理完成时间',
        blank=True,
        null=True
    )
    
    class Meta:
        verbose_name = '数据上传记录'
        verbose_name_plural = '数据上传记录'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.file_name} - {self.status}"


class AnalysisReport(models.Model):
    """
    分析报告模型
    存储生成的分析报告
    """
    
    report_name = models.CharField(
        max_length=200, 
        verbose_name='报告名称'
    )
    report_type = models.CharField(
        max_length=50, 
        verbose_name='报告类型',
        choices=[
            ('daily', '日报'),
            ('weekly', '周报'),
            ('monthly', '月报'),
            ('custom', '自定义'),
        ]
    )
    
    # 分析时间范围
    start_date = models.DateField(
        verbose_name='开始日期'
    )
    end_date = models.DateField(
        verbose_name='结束日期'
    )
    
    # 报告内容
    summary = models.TextField(
        verbose_name='分析总结',
        blank=True,
        null=True
    )
    key_metrics = models.JSONField(
        verbose_name='核心指标',
        default=dict,
        blank=True
    )
    suggestions = models.TextField(
        verbose_name='运营建议',
        blank=True,
        null=True
    )
    
    # 报告文件
    pdf_file = models.FileField(
        upload_to='reports/%Y/%m/', 
        verbose_name='PDF文件',
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name='创建时间'
    )
    
    class Meta:
        verbose_name = '分析报告'
        verbose_name_plural = '分析报告'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.report_name} - {self.start_date} 至 {self.end_date}"
