"""
应用URL路由配置
"""
from django.urls import path
from . import views

urlpatterns = [
    # 首页
    path('', views.dashboard, name='dashboard'),
    
    # 数据上传
    path('upload/', views.data_upload, name='data_upload'),
    path('upload/history/', views.upload_history, name='upload_history'),
    
    # 数据管理
    path('data/', views.data_list, name='data_list'),
    path('data/<int:pk>/edit/', views.data_edit, name='data_edit'),
    path('data/<int:pk>/delete/', views.data_delete, name='data_delete'),
    path('data/bulk-delete/', views.data_bulk_delete, name='data_bulk_delete'),
    
    # 数据分析
    path('analysis/', views.analysis_dashboard, name='analysis_dashboard'),
    path('api/analysis/data/', views.analysis_data_api, name='analysis_data_api'),
    
    # 可视化
    path('visualization/', views.visualization, name='visualization'),
    path('api/charts/', views.charts_api, name='charts_api'),
    path('api/chart/download/<str:chart_type>/', views.chart_download, name='chart_download'),
    
    # 报告
    path('reports/', views.report_list, name='report_list'),
    path('reports/generate/', views.report_generate, name='report_generate'),
    path('reports/<int:pk>/download/', views.report_download, name='report_download'),
    path('reports/<int:pk>/delete/', views.report_delete, name='report_delete'),
]
