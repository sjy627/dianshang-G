"""
数据处理模块
提供数据清洗、验证、导入功能
"""
import pandas as pd
import numpy as np
from datetime import datetime
from decimal import Decimal, InvalidOperation
import re


class DataProcessor:
    """
    数据处理器类
    处理Excel/CSV文件的数据导入
    """
    
    # 必需的字段映射（支持多种字段名格式）
    REQUIRED_FIELDS_MAPPING = {
        'order_id': ['订单号', 'order_id', '订单编号', 'order_no', '订单ID'],
        'user_id': ['用户ID', 'user_id', '用户编号', 'customer_id', '买家ID'],
        'product_category': ['商品类别', 'product_category', '类别', 'category', '商品分类'],
        'order_time': ['下单时间', 'order_time', '订单时间', 'order_date', '购买时间'],
        'payment_amount': ['支付金额', 'payment_amount', '金额', 'amount', '订单金额', '实付金额'],
        'quantity': ['销量', 'quantity', '数量', '购买数量', 'qty'],
        'province': ['省份', 'province', '省', '所在省份'],
        'payment_method': ['支付方式', 'payment_method', '支付渠道', 'payment_type'],
    }
    
    # 可选字段
    OPTIONAL_FIELDS_MAPPING = {
        'product_name': ['商品名称', 'product_name', '商品', 'product'],
        'city': ['城市', 'city', '市'],
        'order_status': ['订单状态', 'order_status', '状态', 'status'],
    }
    
    def __init__(self, file_path):
        """
        初始化数据处理器
        :param file_path: 上传文件的路径
        """
        self.file_path = file_path
        self.df = None
        self.errors = []
        self.warnings = []
        
    def read_file(self):
        """
        读取Excel或CSV文件
        :return: DataFrame或None（如果出错）
        """
        try:
            if self.file_path.endswith('.csv'):
                # 尝试多种编码格式
                encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig']
                for encoding in encodings:
                    try:
                        self.df = pd.read_csv(self.file_path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                if self.df is None:
                    raise ValueError("无法识别文件编码格式")
            elif self.file_path.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(self.file_path)
            else:
                raise ValueError("不支持的文件格式，请上传CSV或Excel文件")
            
            # 去除完全空白的行和列
            self.df = self.df.dropna(how='all').dropna(axis=1, how='all')
            
            return self.df
            
        except Exception as e:
            self.errors.append(f"文件读取失败: {str(e)}")
            return None
    
    def validate_columns(self):
        """
        验证并映射列名
        :return: 是否验证通过
        """
        if self.df is None:
            self.errors.append("未读取到数据")
            return False
        
        # 获取实际的列名
        actual_columns = list(self.df.columns)
        column_mapping = {}
        
        # 匹配必需字段
        for standard_name, possible_names in self.REQUIRED_FIELDS_MAPPING.items():
            matched = False
            for col in actual_columns:
                if col in possible_names:
                    column_mapping[standard_name] = col
                    matched = True
                    break
            if not matched:
                self.errors.append(f"缺少必需字段: {standard_name}（可能的列名: {', '.join(possible_names)}）")
        
        # 匹配可选字段
        for standard_name, possible_names in self.OPTIONAL_FIELDS_MAPPING.items():
            for col in actual_columns:
                if col in possible_names:
                    column_mapping[standard_name] = col
                    break
        
        if self.errors:
            return False
        
        # 重命名列
        reverse_mapping = {v: k for k, v in column_mapping.items()}
        self.df = self.df.rename(columns=reverse_mapping)
        
        return True
    
    def clean_data(self):
        """
        清洗数据
        :return: 清洗后的DataFrame
        """
        if self.df is None:
            return None
        
        initial_count = len(self.df)
        
        # 1. 去除订单号为空的行
        self.df = self.df[self.df['order_id'].notna()]
        self.df = self.df[self.df['order_id'].astype(str).str.strip() != '']
        
        # 2. 清洗订单号（去除空白字符）
        self.df['order_id'] = self.df['order_id'].astype(str).str.strip()
        
        # 3. 清洗用户ID
        self.df['user_id'] = self.df['user_id'].astype(str).str.strip()
        
        # 4. 处理下单时间
        self.df['order_time'] = self.df['order_time'].apply(self._parse_datetime)
        invalid_time_mask = self.df['order_time'].isna()
        if invalid_time_mask.any():
            invalid_count = invalid_time_mask.sum()
            self.warnings.append(f"{invalid_count}条记录的时间格式无效，已跳过")
            self.df = self.df[~invalid_time_mask]
        
        # 5. 处理支付金额
        self.df['payment_amount'] = self.df['payment_amount'].apply(self._parse_amount)
        invalid_amount_mask = self.df['payment_amount'].isna()
        if invalid_amount_mask.any():
            invalid_count = invalid_amount_mask.sum()
            self.warnings.append(f"{invalid_count}条记录的金额无效，已跳过")
            self.df = self.df[~invalid_amount_mask]
        
        # 6. 处理销量
        self.df['quantity'] = self.df['quantity'].apply(self._parse_quantity)
        self.df['quantity'] = self.df['quantity'].fillna(1)  # 默认为1
        
        # 7. 清洗文本字段
        text_columns = ['product_category', 'province', 'payment_method', 'product_name', 'city']
        for col in text_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].fillna('').astype(str).str.strip()
        
        # 8. 处理订单状态
        if 'order_status' in self.df.columns:
            self.df['order_status'] = self.df['order_status'].apply(self._normalize_status)
        else:
            self.df['order_status'] = 'completed'
        
        # 9. 去除重复订单（保留最新的一条）
        before_dedup = len(self.df)
        self.df = self.df.sort_values('order_time').drop_duplicates(subset=['order_id'], keep='last')
        after_dedup = len(self.df)
        if before_dedup > after_dedup:
            self.warnings.append(f"已去除 {before_dedup - after_dedup} 条重复订单")
        
        final_count = len(self.df)
        if initial_count > final_count:
            self.warnings.append(f"数据清洗: 从 {initial_count} 条记录中保留 {final_count} 条有效记录")
        
        return self.df
    
    def _parse_datetime(self, value):
        """
        解析日期时间
        :param value: 原始值
        :return: datetime对象或None
        """
        if pd.isna(value):
            return None
        
        if isinstance(value, datetime):
            return value
        
        value_str = str(value).strip()
        
        # 尝试多种日期格式
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y/%m/%d %H:%M:%S',
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%d/%m/%Y %H:%M:%S',
            '%d-%m-%Y %H:%M:%S',
            '%m/%d/%Y %H:%M:%S',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(value_str, fmt)
            except ValueError:
                continue
        
        # 尝试使用pandas的to_datetime
        try:
            return pd.to_datetime(value_str)
        except:
            return None
    
    def _parse_amount(self, value):
        """
        解析金额
        :param value: 原始值
        :return: Decimal或None
        """
        if pd.isna(value):
            return None
        
        try:
            # 去除货币符号和千分位分隔符
            if isinstance(value, str):
                value = value.replace('¥', '').replace(',', '').replace('元', '').strip()
            amount = Decimal(str(value))
            # 金额必须为正数
            if amount < 0:
                return None
            return amount
        except (ValueError, InvalidOperation):
            return None
    
    def _parse_quantity(self, value):
        """
        解析数量
        :param value: 原始值
        :return: int或None
        """
        if pd.isna(value):
            return None
        
        try:
            qty = int(float(value))
            return max(1, qty)  # 最小为1
        except (ValueError, TypeError):
            return None
    
    def _normalize_status(self, value):
        """
        标准化订单状态
        :param value: 原始状态值
        :return: 标准化后的状态
        """
        if pd.isna(value):
            return 'completed'
        
        status_map = {
            'completed': ['已完成', '完成', 'success', 'done', 'finish'],
            'pending': ['待支付', '待付款', 'pending', 'unpaid'],
            'paid': ['已支付', '已付款', 'paid'],
            'shipped': ['已发货', '发货', 'shipped'],
            'cancelled': ['已取消', '取消', 'cancelled', 'canceled'],
            'refunded': ['已退款', '退款', 'refunded', 'returned'],
        }
        
        value_str = str(value).strip().lower()
        
        for standard, variants in status_map.items():
            if value_str in [v.lower() for v in variants]:
                return standard
        
        return 'completed'  # 默认状态
    
    def get_data_dicts(self):
        """
        将DataFrame转换为字典列表
        :return: 字典列表
        """
        if self.df is None or self.df.empty:
            return []
        
        records = []
        for _, row in self.df.iterrows():
            record = {
                'order_id': str(row['order_id']),
                'user_id': str(row['user_id']),
                'product_category': str(row.get('product_category', '')),
                'product_name': str(row.get('product_name', '')),
                'order_time': row['order_time'],
                'payment_amount': row['payment_amount'],
                'quantity': int(row.get('quantity', 1)),
                'province': str(row.get('province', '')),
                'city': str(row.get('city', '')),
                'payment_method': str(row.get('payment_method', '')),
                'order_status': str(row.get('order_status', 'completed')),
            }
            records.append(record)
        
        return records
    
    def process(self):
        """
        完整的数据处理流程
        :return: (成功标志, 数据字典列表, 错误列表, 警告列表)
        """
        # 1. 读取文件
        if self.read_file() is None:
            return False, [], self.errors, self.warnings
        
        # 2. 验证列名
        if not self.validate_columns():
            return False, [], self.errors, self.warnings
        
        # 3. 清洗数据
        self.clean_data()
        
        # 4. 转换为字典
        records = self.get_data_dicts()
        
        if not records:
            self.errors.append("没有有效的数据记录")
            return False, [], self.errors, self.warnings
        
        return True, records, self.errors, self.warnings
