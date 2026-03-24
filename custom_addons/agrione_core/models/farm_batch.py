# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class FarmBatch(models.Model):
    _name = 'farm.batch'
    _description = 'Hồ sơ Lứa Nuôi / Mùa Vụ'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Mã Lứa', required=True, copy=False, readonly=True, default=lambda self: _('Mới'))
    product_id = fields.Many2one('product.template', string='Giống / Cây trồng', domain=[('x_agri_type', '=', 'seed')], required=True, tracking=True)
    location_id = fields.Many2one('stock.location', string='Khu Vực Nuôi', domain=[('x_is_farm_zone', '=', True)], required=True, tracking=True)
    start_date = fields.Date(string='Ngày Bắt Đầu', default=fields.Date.context_today, tracking=True)
    expected_harvest_date = fields.Date(string='Dự Kiến Thu Hoạch', tracking=True)
    state = fields.Selection([
        ('draft', 'Mới lên kế hoạch'),
        ('in_progress', 'Đang thực hiện'),
        ('done', 'Đã thu hoạch'),
    ], string='Trạng Thái', default='draft', tracking=True)
    manager_id = fields.Many2one('res.users', string='Người Phụ Trách', default=lambda self: self.env.user, tracking=True)
    
    consumption_ids = fields.One2many('farm.consumption', 'batch_id', string='Lịch sử Tiêu Hao')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Mới')) == _('Mới'):
                vals['name'] = self.env['ir.sequence'].next_by_code('farm.batch') or _('Mới')
        return super().create(vals_list)

    def action_start(self):
        for record in self:
            record.state = 'in_progress'

    def action_done(self):
        for record in self:
            record.state = 'done'


class FarmConsumption(models.Model):
    _name = 'farm.consumption'
    _description = 'Lịch sử Tiêu Hao Vật Tư'

    batch_id = fields.Many2one('farm.batch', string='Lứa Nuôi', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Vật Tư', domain=[('product_tmpl_id.x_agri_type', '=', 'supply')], required=True)
    quantity = fields.Float(string='Số Lượng Tiêu Hao', required=True, default=1.0)
    date = fields.Date(string='Ngày Tiêu Hao', default=fields.Date.context_today)
    picking_id = fields.Many2one('stock.picking', string='Phiếu Xuất Kho', readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        consumptions = super().create(vals_list)
        consumptions._create_stock_picking()
        return consumptions

    def _create_stock_picking(self):
        StockMove = self.env['stock.move']
        
        # Lấy địa điểm tiêu hao ảo / inventory loss
        scrap_location = self.env['stock.location'].search([('usage', '=', 'inventory'), ('company_id', 'in', [self.env.company.id, False])], limit=1)
        dest_location_id = scrap_location.id if scrap_location else self.env.ref('stock.location_inventory').id

        for record in self:
            if not record.picking_id and record.batch_id.state == 'in_progress':
                # Tạo trực tiếp stock.move và validate nó luôn (Trừ kho ngay lập tức)
                move = StockMove.create({
                    'reference': f'Tiêu hao cho {record.batch_id.name}',
                    'product_id': record.product_id.id,
                    'product_uom_qty': record.quantity,
                    'product_uom': record.product_id.uom_id.id,
                    'location_id': record.batch_id.location_id.id,
                    'location_dest_id': dest_location_id,
                    'origin': record.batch_id.name,
                })
                move._action_confirm()

                # Ghi nhận số lượng hoàn thành trực tiếp trên move (Odoo 17+ hỗ trợ set quantity thảng trên move)
                move.quantity = record.quantity
                move.picked = True
                move._action_done()
                
                # Link vào dòng tiêu hao (trong workflow này ta tạo Picking để dễ gắn kết hơn, 
                # nhưng dùng Stock Move trực tiếp cũng là 1 cách tốt). 
                # Ở đây chúng ta gán picking_id nều move có sinh ra picking, nếu k thì có thể bỏ qua.
                if move.picking_id:
                    record.picking_id = move.picking_id.id
