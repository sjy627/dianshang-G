"""
Django Admin配置
注册模型到管理后台
"""
from django.contrib import admin
from .models import SalesData, DataUpload, AnalysisReport


@admin.register(SalesData)
class SalesDataAdmin(admin.ModelAdmin):
    """销售数据管理后台配置"""
    list_display = [
        'order_id', 'user_id', 'product_category', 
        'payment_amount', 'quantity', 'province', 
        'payment_method', 'order_status', 'order_time'
    ]
    list_filter = [
        'product_category', 'province', 'payment_method', 
        'order_status', 'order_time'
    ]
    search_fields = ['order_id', 'user_id', 'product_name']
    date_hierarchy = 'order_time'
    ordering = ['-order_time']


@admin.register(DataUpload)
class DataUploadAdmin(admin.ModelAdmin):
    """数据上传记录管理后台配置"""
    list_display = [
        'file_name', 'record_count', 'success_count', 
        'error_count', 'status', 'uploaded_at'
    ]
    list_filter = ['status', 'uploaded_at']
    readonly_fields = [
        'file_name', 'file_size', 'record_count', 
        'success_count', 'error_count', 'error_message', 
        'status', 'uploaded_at', 'processed_at'
    ]


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    """分析报告管理后台配置"""
    list_display = [
        'report_name', 'report_type', 'start_date', 
        'end_date', 'created_at'
    ]
    list_filter = ['report_type', 'created_at']
    search_fields = ['report_name']
    date_hierarchy = 'created_at'
