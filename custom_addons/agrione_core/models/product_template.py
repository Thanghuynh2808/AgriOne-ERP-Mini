# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    x_agri_type = fields.Selection([
        ('supply', 'Vật tư (Supplies)'),
        ('seed', 'Giống (Seeds/Breeds)'),
        ('finished_good', 'Thành phẩm (Finished Goods)'),
    ], string='Phân loại Nông nghiệp', help="Phân loại nhanh cho mục đích quản lý trang trại.")

    x_storage_conditions = fields.Char(string='Điều kiện Bảo quản', help='Ví dụ: Kho lạnh < 5 độ, Nơi khô ráo.')

    x_active_ingredient = fields.Char(string='Thành phần/Hoạt chất', help='NPK 20-20-15, Vaccine LMLM...')
