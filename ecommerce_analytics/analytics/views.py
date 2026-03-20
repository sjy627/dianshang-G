"""
视图函数
处理所有页面请求和业务逻辑
"""
import os
import json
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Q
from django.conf import settings

from .models import SalesData, DataUpload, AnalysisReport
from .data_processor import DataProcessor
from .analytics_engine import AnalyticsEngine
from .visualization import DashboardCharts, ChartGenerator
from .report_generator import PDFReportGenerator


def dashboard(request):
    """
    首页仪表盘
    展示核心指标概览
    """
    # 获取最近30天的数据
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    
    analytics = AnalyticsEngine(start_date, end_date)
    metrics = analytics.get_overview_metrics()
    
    # 获取最近上传记录
    recent_uploads = DataUpload.objects.all()[:5]
    
    # 获取最近生成的报告
    recent_reports = AnalysisReport.objects.all()[:5]
    
    # 数据总量统计
    total_records = SalesData.objects.count()
    
    context = {
        'metrics': metrics,
        'recent_uploads': recent_uploads,
        'recent_reports': recent_reports,
        'total_records': total_records,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'analytics/dashboard.html', context)


# ==================== 数据上传视图 ====================

def data_upload(request):
    """
    数据上传页面
    处理Excel/CSV文件上传
    """
    if request.method == 'POST':
        if 'file' not in request.FILES:
            messages.error(request, '请选择要上传的文件')
            return redirect('data_upload')
        
        uploaded_file = request.FILES['file']
        
        # 验证文件类型
        allowed_extensions = ['.csv', '.xlsx', '.xls']
        file_ext = os.path.splitext(uploaded_file.name)[1].lower()
        
        if file_ext not in allowed_extensions:
            messages.error(request, '不支持的文件格式，请上传CSV或Excel文件')
            return redirect('data_upload')
        
        # 保存上传记录
        upload_record = DataUpload.objects.create(
            file_name=uploaded_file.name,
            file_path=uploaded_file,
            file_size=uploaded_file.size,
            status='pending'
        )
        
        # 处理文件
        try:
            file_path = upload_record.file_path.path
            processor = DataProcessor(file_path)
            success, records, errors, warnings = processor.process()
            
            if not success:
                upload_record.status = 'failed'
                upload_record.error_message = '\n'.join(errors)
                upload_record.save()
                messages.error(request, f'文件处理失败: {"; ".join(errors)}')
                return redirect('data_upload')
            
            # 导入数据到数据库
            success_count = 0
            error_count = 0
            
            for record in records:
                try:
                    SalesData.objects.create(**record)
                    success_count += 1
                except Exception as e:
                    error_count += 1
            
            # 更新上传记录
            upload_record.record_count = len(records)
            upload_record.success_count = success_count
            upload_record.error_count = error_count
            upload_record.status = 'success' if error_count == 0 else 'partial'
            upload_record.processed_at = datetime.now()
            upload_record.save()
            
            # 显示警告信息
            for warning in warnings:
                messages.warning(request, warning)
            
            messages.success(
                request, 
                f'成功导入 {success_count} 条记录' + 
                (f'，{error_count} 条失败' if error_count > 0 else '')
            )
            return redirect('data_list')
            
        except Exception as e:
            upload_record.status = 'failed'
            upload_record.error_message = str(e)
            upload_record.save()
            messages.error(request, f'文件处理出错: {str(e)}')
            return redirect('data_upload')
    
    return render(request, 'analytics/upload.html')


def upload_history(request):
    """
    上传历史记录页面
    """
    uploads = DataUpload.objects.all().order_by('-uploaded_at')
    
    # 分页
    paginator = Paginator(uploads, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'analytics/upload_history.html', context)


# ==================== 数据管理视图 ====================

def data_list(request):
    """
    数据列表页面
    支持筛选和分页
    """
    # 获取筛选参数
    search_query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')
    province_filter = request.GET.get('province', '')
    payment_filter = request.GET.get('payment', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    # 构建查询
    queryset = SalesData.objects.all().order_by('-order_time')
    
    if search_query:
        queryset = queryset.filter(
            Q(order_id__icontains=search_query) |
            Q(user_id__icontains=search_query) |
            Q(product_name__icontains=search_query)
        )
    
    if category_filter:
        queryset = queryset.filter(product_category=category_filter)
    
    if province_filter:
        queryset = queryset.filter(province=province_filter)
    
    if payment_filter:
        queryset = queryset.filter(payment_method=payment_filter)
    
    if date_from:
        queryset = queryset.filter(order_time__date__gte=date_from)
    
    if date_to:
        queryset = queryset.filter(order_time__date__lte=date_to)
    
    # 获取筛选选项
    categories = SalesData.objects.values_list('product_category', flat=True).distinct()
    provinces = SalesData.objects.values_list('province', flat=True).distinct()
    payments = SalesData.objects.values_list('payment_method', flat=True).distinct()
    
    # 分页
    paginator = Paginator(queryset, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'provinces': provinces,
        'payments': payments,
        'search_query': search_query,
        'category_filter': category_filter,
        'province_filter': province_filter,
        'payment_filter': payment_filter,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'analytics/data_list.html', context)


def data_edit(request, pk):
    """
    编辑销售数据
    """
    record = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        record.order_id = request.POST.get('order_id')
        record.user_id = request.POST.get('user_id')
        record.product_category = request.POST.get('product_category')
        record.product_name = request.POST.get('product_name')
        record.payment_amount = request.POST.get('payment_amount')
        record.quantity = request.POST.get('quantity')
        record.province = request.POST.get('province')
        record.city = request.POST.get('city')
        record.payment_method = request.POST.get('payment_method')
        record.order_status = request.POST.get('order_status')
        
        try:
            record.save()
            messages.success(request, '数据更新成功')
            return redirect('data_list')
        except Exception as e:
            messages.error(request, f'更新失败: {str(e)}')
    
    context = {
        'record': record,
    }
    return render(request, 'analytics/data_edit.html', context)


def data_delete(request, pk):
    """
    删除销售数据
    """
    record = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        record.delete()
        messages.success(request, '数据删除成功')
        return redirect('data_list')
    
    context = {
        'record': record,
    }
    return render(request, 'analytics/data_delete.html', context)


@require_http_methods(["POST"])
def data_bulk_delete(request):
    """
    批量删除数据
    """
    ids = request.POST.getlist('ids')
    
    if ids:
        SalesData.objects.filter(id__in=ids).delete()
        messages.success(request, f'成功删除 {len(ids)} 条记录')
    else:
        messages.warning(request, '未选择要删除的记录')
    
    return redirect('data_list')


# ==================== 数据分析视图 ====================

def analysis_dashboard(request):
    """
    数据分析仪表盘页面
    """
    # 获取日期范围参数
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    context = {
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'analytics/analysis.html', context)


def analysis_data_api(request):
    """
    分析数据API
    返回JSON格式的分析数据
    """
    # 获取日期范围参数
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    # 创建分析引擎
    analytics = AnalyticsEngine(date_from, date_to)
    
    # 获取所有分析数据
    data = analytics.get_all_analytics()
    
    return JsonResponse(data)


# ==================== 可视化视图 ====================

def visualization(request):
    """
    可视化展示页面
    """
    # 获取日期范围参数
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    # 创建分析引擎
    analytics = AnalyticsEngine(date_from, date_to)
    data = analytics.get_all_analytics()
    
    # 生成图表
    dashboard = DashboardCharts(data)
    charts = dashboard.generate_all_charts()
    
    context = {
        'charts': charts,
        'date_from': date_from,
        'date_to': date_to,
        'metrics': data['overview'],
    }
    return render(request, 'analytics/visualization.html', context)


def charts_api(request):
    """
    图表数据API
    返回图表的base64编码或Plotly JSON
    """
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    chart_type = request.GET.get('type', 'all')
    
    analytics = AnalyticsEngine(date_from, date_to)
    data = analytics.get_all_analytics()
    
    generator = ChartGenerator()
    charts = {}
    
    if chart_type in ['all', 'daily']:
        daily = data['time_analysis']['daily']
        if daily['dates']:
            charts['daily'] = generator.create_sales_trend_chart(
                daily['dates'], daily['sales'], daily['orders']
            )
    
    if chart_type in ['all', 'category']:
        category = data['product_analysis']['category_sales']
        if category['categories']:
            charts['category'] = generator.create_category_ranking_chart(
                category['categories'], category['sales']
            )
    
    if chart_type in ['all', 'payment']:
        payment = data['transaction_analysis']['payment_methods']
        if payment['methods']:
            charts['payment'] = generator.create_payment_pie_chart(
                payment['methods'], payment['sales']
            )
    
    return JsonResponse(charts)


def chart_download(request, chart_type):
    """
    下载图表图片
    """
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    analytics = AnalyticsEngine(date_from, date_to)
    data = analytics.get_all_analytics()
    generator = ChartGenerator()
    
    # 生成指定类型的图表
    if chart_type == 'daily':
        daily = data['time_analysis']['daily']
        img_data = generator.create_sales_trend_chart(
            daily['dates'], daily['sales'], daily['orders']
        )
    elif chart_type == 'category':
        category = data['product_analysis']['category_sales']
        img_data = generator.create_category_ranking_chart(
            category['categories'], category['sales']
        )
    elif chart_type == 'payment':
        payment = data['transaction_analysis']['payment_methods']
        img_data = generator.create_payment_pie_chart(
            payment['methods'], payment['sales']
        )
    else:
        return HttpResponse('Invalid chart type', status=400)
    
    # 解码base64并返回图片
    import base64
    img_bytes = base64.b64decode(img_data)
    
    response = HttpResponse(img_bytes, content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="{chart_type}_chart.png"'
    return response


# ==================== 报告视图 ====================

def report_list(request):
    """
    报告列表页面
    """
    reports = AnalysisReport.objects.all().order_by('-created_at')
    
    # 分页
    paginator = Paginator(reports, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'analytics/report_list.html', context)


def report_generate(request):
    """
    生成分析报告
    """
    if request.method == 'POST':
        report_name = request.POST.get('report_name')
        report_type = request.POST.get('report_type')
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')
        
        try:
            # 生成PDF报告
            generator = PDFReportGenerator(date_from, date_to)
            
            # 保存到媒体目录
            filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            output_path = generator.generate_report(filepath)
            
            # 创建报告记录
            report = AnalysisReport.objects.create(
                report_name=report_name,
                report_type=report_type,
                start_date=date_from or datetime.now().date(),
                end_date=date_to or datetime.now().date(),
                pdf_file=f'reports/{filename}',
                key_metrics=generator.analytics.get_overview_metrics()
            )
            
            messages.success(request, '报告生成成功')
            return redirect('report_list')
            
        except Exception as e:
            messages.error(request, f'报告生成失败: {str(e)}')
            return redirect('report_list')
    
    return render(request, 'analytics/report_generate.html')


def report_download(request, pk):
    """
    下载报告
    """
    report = get_object_or_404(AnalysisReport, pk=pk)
    
    if report.pdf_file:
        file_path = report.pdf_file.path
        if os.path.exists(file_path):
            return FileResponse(
                open(file_path, 'rb'),
                as_attachment=True,
                filename=os.path.basename(file_path)
            )
    
    messages.error(request, '报告文件不存在')
    return redirect('report_list')


def report_delete(request, pk):
    """
    删除报告
    """
    report = get_object_or_404(AnalysisReport, pk=pk)
    
    if request.method == 'POST':
        # 删除文件
        if report.pdf_file:
            file_path = report.pdf_file.path
            if os.path.exists(file_path):
                os.remove(file_path)
        
        report.delete()
        messages.success(request, '报告删除成功')
        return redirect('report_list')
    
    context = {
        'report': report,
    }
    return render(request, 'analytics/report_delete.html', context)
