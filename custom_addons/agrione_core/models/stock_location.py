# -*- coding: utf-8 -*-
from odoo import models, fields

class StockLocation(models.Model):
    _inherit = 'stock.location'

    x_is_farm_zone = fields.Boolean(
        string='Là khu vực Trang trại?', 
        default=False,
        help="Check nếu địa điểm này là khu vực nuôi trồng thực tế (Chuồng, Lô đất,...) thay vì kho chứa."
    )
