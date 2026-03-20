# 电商销售数据分析可视化系统

基于 Python + Django 框架开发的电商销售数据分析可视化 Web 应用，面向电商运营人员，提供销售数据上传、多维度分析、可视化展示和分析报告生成功能。

## 功能特性

### 1. 数据上传
- 支持 Excel (.xlsx, .xls) 和 CSV 格式文件导入
- 智能字段映射，兼容多种列名格式
- 自动数据清洗（去重、格式转换、异常值处理）
- 上传历史记录管理

### 2. 数据管理
- 销售数据列表展示（支持分页）
- 多维度筛选（订单号、类别、省份、支付方式、时间范围）
- 单条数据编辑和删除
- 批量删除功能

### 3. 数据分析
- **时间维度**：日/周/月销售趋势、24小时分布、星期分布
- **商品维度**：类别销售排行、热销/滞销商品识别
- **用户维度**：省份消费分布、客单价分析、复购率统计
- **交易维度**：支付方式占比、订单转化率

### 4. 可视化展示
- 使用 Matplotlib/Seaborn 生成静态图表
- 使用 Plotly 生成交互式图表
- 支持图表下载（PNG格式）
- 图表类型：折线图、柱状图、饼图、热力图

### 5. 报告生成
- 自动生成销售分析总结
- 包含核心指标、分析结果、运营建议
- 支持导出为 PDF 格式

## 技术栈

- **后端**：Python 3.8+、Django 4.2+
- **数据处理**：Pandas、NumPy
- **可视化**：Matplotlib、Seaborn、Plotly
- **前端**：Bootstrap 5、Bootstrap Icons
- **PDF生成**：ReportLab
- **数据库**：SQLite（默认，可配置为MySQL/PostgreSQL）

## 项目结构

```
ecommerce_analytics/
├── analytics/                  # 数据分析应用
│   ├── migrations/            # 数据库迁移文件
│   ├── __init__.py
│   ├── admin.py               # 后台管理配置
│   ├── analytics_engine.py    # 数据分析引擎
│   ├── data_processor.py      # 数据处理模块
│   ├── models.py              # 数据模型
│   ├── report_generator.py    # 报告生成器
│   ├── urls.py                # URL路由
│   ├── views.py               # 视图函数
│   └── visualization.py       # 可视化模块
├── ecommerce_analytics/        # 项目配置
│   ├── __init__.py
│   ├── settings.py            # 项目设置
│   ├── urls.py                # 根URL配置
│   └── wsgi.py                # WSGI配置
├── templates/                  # HTML模板
│   ├── base.html              # 基础模板
│   └── analytics/             # 应用模板
│       ├── dashboard.html
│       ├── upload.html
│       ├── data_list.html
│       ├── analysis.html
│       ├── visualization.html
│       └── ...
├── static/                     # 静态文件
│   ├── css/
│   ├── js/
│   └── uploads/
├── media/                      # 上传文件存储
├── manage.py                   # Django管理脚本
├── requirements.txt            # 依赖包列表
└── README.md                   # 项目说明
```

## 环境配置

### 1. 克隆项目

```bash
cd ecommerce_analytics
```

### 2. 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 数据库迁移

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 创建超级用户

```bash
python manage.py createsuperuser
```

### 6. 运行开发服务器

```bash
python manage.py runserver
```

访问 http://127.0.0.1:8000/ 即可使用系统。

## 使用教程

### 1. 数据上传

1. 点击导航栏"数据管理" → "数据上传"
2. 拖拽或选择 Excel/CSV 文件
3. 系统自动解析并导入数据
4. 查看上传历史了解处理结果

**数据格式要求**：

| 字段 | 说明 | 示例 |
|------|------|------|
| 订单号 | 唯一标识 | ORD2024001 |
| 用户ID | 购买用户标识 | USER001 |
| 商品类别 | 商品分类 | 电子产品 |
| 下单时间 | 订单时间 | 2024-01-15 14:30:00 |
| 支付金额 | 订单金额 | 2999.00 |
| 销量 | 购买数量 | 1 |
| 省份 | 用户所在省份 | 广东省 |
| 支付方式 | 支付渠道 | 支付宝 |

### 2. 数据管理

1. 点击"数据管理" → "数据列表"
2. 使用筛选条件查找特定数据
3. 点击编辑或删除按钮管理单条数据
4. 使用复选框批量删除数据

### 3. 数据分析

1. 点击导航栏"数据分析"
2. 选择分析时间范围
3. 查看各类分析图表和指标
4. 图表支持交互操作

### 4. 可视化展示

1. 点击导航栏"可视化"
2. 选择时间范围刷新图表
3. 点击下载按钮保存图表
4. 查看核心指标卡片

### 5. 生成报告

1. 点击导航栏"报告"
2. 点击"生成新报告"
3. 填写报告名称和选择时间范围
4. 系统自动生成 PDF 报告
5. 下载或删除报告

## 配置说明

### 修改数据库配置

编辑 `ecommerce_analytics/settings.py`：

```python
# MySQL 示例
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'your_database',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 修改时区和语言

```python
# settings.py
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
```

### 配置静态文件（生产环境）

```python
# settings.py
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

运行收集命令：
```bash
python manage.py collectstatic
```

## 生产部署

### 使用 Gunicorn + Nginx

1. 安装 Gunicorn：
```bash
pip install gunicorn
```

2. 启动 Gunicorn：
```bash
gunicorn ecommerce_analytics.wsgi:application --bind 0.0.0.0:8000
```

3. 配置 Nginx 反向代理（参考配置）：
```nginx
server {
    listen 80;
    server_name your_domain.com;

    location /static/ {
        alias /path/to/staticfiles/;
    }

    location /media/ {
        alias /path/to/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 常见问题

### 1. 中文乱码问题

确保 CSV 文件使用 UTF-8 编码保存。如果使用 Excel 编辑，建议另存为时选择 CSV UTF-8 格式。

### 2. 大数据量处理

对于超过 10 万条记录的大文件，建议：
- 分批上传
- 增加服务器内存
- 使用 MySQL/PostgreSQL 替代 SQLite

### 3. 图表不显示

检查浏览器控制台是否有 JavaScript 错误，确保网络可以访问 Plotly CDN。

## 更新日志

### v1.0.0 (2024-01)
- 初始版本发布
- 实现数据上传、管理、分析、可视化、报告功能
- 支持 Excel/CSV 导入
- 支持 PDF 报告导出

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
