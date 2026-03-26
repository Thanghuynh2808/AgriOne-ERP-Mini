# -*- coding: utf-8 -*-
from odoo import models, fields, api

class FarmBatchCloseWizard(models.TransientModel):
    _name = 'farm.batch.close.wizard'
    _description = 'Thông báo kết thúc lứa nuôi'

    batch_id = fields.Many2one('farm.batch', string='Lứa nuôi', readonly=True)
    message = fields.Text(string='Thông báo', default='Quyết toán hoàn tất. Bạn có muốn in báo cáo lứa nuôi không?')

    def action_print_report(self):
        self.ensure_one()
        # Trả về action in báo cáo đã có sẵn
        return self.env.ref('agrione_core.action_report_farm_batch_closure').report_action(self.batch_id)
