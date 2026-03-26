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
    company_id = fields.Many2one('res.company', string='Công ty', default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id')
    
    analytic_account_id = fields.Many2one('account.analytic.account', string='Tài Khoản Kế Toán', readonly=True, copy=False, tracking=True)
    
    total_cost = fields.Monetary(string='Tổng Chi Phí Thực Tế', compute='_compute_financials', currency_field='currency_id')
    total_revenue = fields.Monetary(string='Tổng Doanh Thu', compute='_compute_financials', currency_field='currency_id')
    gross_margin = fields.Monetary(string='Lãi/(Lỗ)', compute='_compute_financials', currency_field='currency_id')

    consumption_ids = fields.One2many('farm.consumption', 'batch_id', string='Lịch sử Tiêu Hao')
    harvest_ids = fields.One2many('farm.harvest', 'batch_id', string='Lịch sử Thu Hoạch')

    @api.depends('analytic_account_id', 'consumption_ids')
    def _compute_financials(self):
        for record in self:
            if record.analytic_account_id:
                lines = self.env['account.analytic.line'].search([('account_id', '=', record.analytic_account_id.id)])
                cost = sum(l.amount for l in lines if l.amount < 0)
                revenue = sum(l.amount for l in lines if l.amount > 0)
                record.total_cost = abs(cost)
                record.total_revenue = revenue
                record.gross_margin = revenue + cost
            else:
                record.total_cost = 0.0
                record.total_revenue = 0.0
                record.gross_margin = 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Mới')) == _('Mới'):
                vals['name'] = self.env['ir.sequence'].next_by_code('farm.batch') or _('Mới')
        return super().create(vals_list)

    def action_start(self):
        for record in self:
            if not record.analytic_account_id:
                plan = self.env['account.analytic.plan'].sudo().search([], limit=1)
                if not plan:
                    plan = self.env['account.analytic.plan'].sudo().create({'name': 'Kế toán Trang trại'})
                
                analytic_acc = self.env['account.analytic.account'].sudo().create({
                    'name': record.name,
                    'plan_id': plan.id,
                    'company_id': record.company_id.id,
                })
                record.analytic_account_id = analytic_acc.id

            record.state = 'in_progress'
            
            # Tự động tạo một Hoạt động nhắc nhở cho Người phụ trách
            record.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=record.manager_id.id,
                summary=f'Bắt đầu theo dõi lứa {record.name}',
                note=f'Lứa nuôi {record.product_id.name} đã bắt đầu. Vui lòng cập nhật nhật ký tiêu hao hàng ngày.'
            )

    def action_done(self):
        for record in self:
            record.state = 'done'
            # 1. Đánh dấu các hoạt động liên quan là đã hoàn thành
            record.activity_feedback(['mail.mail_activity_data_todo'])
            
            # 2. Gửi thông báo cho Chủ trang trại (Manager)
            # Tìm tất cả những người trong nhóm Manager để gửi tin nhắn
            manager_group = self.env.ref('agrione_core.group_farm_manager')
            manager_partners = manager_group.users.partner_id
            
            record.message_post(
                body=f'📣 <b>Thông báo:</b> Lứa nuôi <b>{record.name}</b> ({record.product_id.name}) đã hoàn thành thu hoạch bởi {self.env.user.name}. Mời sếp vào kiểm tra quyết toán.',
                partner_ids=manager_partners.ids,
                message_type='notification',
                subtype_xmlid='mail.mt_comment'
            )
        
        # Sau khi xong, mở wizard hỏi in báo cáo (chỉ áp dụng khi bấm trên form - single record)
        if len(self) == 1:
            return {
                'name': 'Quyết toán hoàn tất',
                'type': 'ir.actions.act_window',
                'res_model': 'farm.batch.close.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {
                    'default_batch_id': self.id,
                }
            }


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
        # Sử dụng sudo() để cho phép công nhân thực hiện trừ kho mà không cần quyền Admin kho
        StockMove = self.env['stock.move'].sudo()
        
        scrap_location = self.env['stock.location'].sudo().search([('usage', '=', 'inventory'), ('company_id', 'in', [self.env.company.id, False])], limit=1)
        dest_location_id = scrap_location.id if scrap_location else self.env.ref('stock.location_inventory').id

        for record in self:
            if not record.picking_id and record.batch_id.state == 'in_progress':
                move = StockMove.create({
                    'description_picking': f'Tiêu hao cho {record.batch_id.name}',
                    'product_id': record.product_id.id,
                    'product_uom_qty': record.quantity,
                    'product_uom': record.product_id.uom_id.id,
                    'location_id': record.batch_id.location_id.id,
                    'location_dest_id': dest_location_id,
                })
                move._action_confirm()

                move.quantity = record.quantity
                move.picked = True
                move._action_done()
                
                if move.picking_id:
                    record.picking_id = move.picking_id.id
                
                if record.batch_id.analytic_account_id:
                    unit_price = record.product_id.standard_price or record.product_id.list_price or 0.0
                    cost = record.quantity * unit_price
                    
                    self.env['account.analytic.line'].sudo().create({
                        'name': f'Tiêu hao vật tư: {record.product_id.name}',
                        'account_id': record.batch_id.analytic_account_id.id,
                        'amount': -cost,
                        'date': record.date,
                        'product_id': record.product_id.id,
                        'product_uom_id': record.product_id.uom_id.id,
                        'unit_amount': record.quantity,
                        'company_id': record.batch_id.company_id.id or self.env.company.id,
                    })
class FarmHarvest(models.Model):
    _name = 'farm.harvest'
    _description = 'Lịch sử Thu Hoạch'

    batch_id = fields.Many2one('farm.batch', string='Lứa Nuôi', required=True, ondelete='cascade')
    company_id = fields.Many2one('res.company', string='Công ty', related='batch_id.company_id', store=True)
    currency_id = fields.Many2one('res.currency', string='Tiền tệ', related='company_id.currency_id')
    product_id = fields.Many2one('product.product', string='Thành Phẩm', domain=[('product_tmpl_id.x_agri_type', '=', 'finished_good')], required=True)
    quantity = fields.Float(string='Số Lượng Thu Hoạch (Kg/Con)', required=True, default=1.0)
    date = fields.Date(string='Ngày Thu Hoạch', default=fields.Date.context_today)
    unit_cost = fields.Float(string='Giá Vốn/Đơn Vị', compute='_compute_unit_cost', store=True)
    picking_id = fields.Many2one('stock.picking', string='Phiếu Nhập Kho', readonly=True)

    @api.depends('batch_id.total_cost', 'quantity')
    def _compute_unit_cost(self):
        for record in self:
            if record.quantity > 0:
                record.unit_cost = record.batch_id.total_cost / record.quantity
            else:
                record.unit_cost = 0.0

    def action_harvest(self):
        # Sử dụng sudo() để xử lý luồng nhập kho thu hoạch cho công nhân
        StockMove = self.env['stock.move'].sudo()
        StockPicking = self.env['stock.picking'].sudo()
        for record in self:
            if not record.picking_id:
                picking_type = self.env['stock.picking.type'].sudo().search([('code', '=', 'incoming'), ('company_id', '=', record.company_id.id)], limit=1)
                
                dest_location = self.env.ref('stock.stock_location_stock', raise_if_not_found=False)
                if not dest_location:
                    dest_location = self.env['stock.location'].sudo().search([('usage', '=', 'internal'), ('company_id', '=', record.company_id.id)], limit=1)
                
                src_location = self.env['stock.location'].sudo().search([('usage', '=', 'production'), ('company_id', 'in', [record.company_id.id, False])], limit=1)
                if not src_location:
                    src_location = self.env.ref('stock.location_production')

                picking = StockPicking.create({
                    'picking_type_id': picking_type.id,
                    'location_id': src_location.id,
                    'location_dest_id': dest_location.id if dest_location else record.batch_id.location_id.id,
                    'origin': record.batch_id.name,
                })

                move = StockMove.create({
                    'description_picking': f'Thu hoạch {record.batch_id.name}',
                    'picking_id': picking.id,
                    'product_id': record.product_id.id,
                    'product_uom_qty': record.quantity,
                    'product_uom': record.product_id.uom_id.id,
                    'location_id': src_location.id,
                    'location_dest_id': dest_location.id if dest_location else record.batch_id.location_id.id,
                })

                picking.action_confirm()
                picking.action_assign()
                
                for move in picking.move_ids:
                    move.quantity = record.quantity
                    move.picked = True
                
                picking.button_validate()

                record.picking_id = picking.id
                
                if record.batch_id.analytic_account_id:
                    revenue_value = record.quantity * record.product_id.list_price
                    if revenue_value > 0:
                        self.env['account.analytic.line'].sudo().create({
                            'name': f'Thu hoạch thành phẩm: {record.product_id.name}',
                            'account_id': record.batch_id.analytic_account_id.id,
                            'amount': revenue_value,
                            'date': record.date,
                            'product_id': record.product_id.id,
                            'product_uom_id': record.product_id.uom_id.id,
                            'unit_amount': record.quantity,
                            'company_id': record.company_id.id or self.env.company.id,
                        })
