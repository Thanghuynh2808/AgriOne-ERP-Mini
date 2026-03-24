{
    'name': 'AgriOne ERP Core',
    'version': '1.0',
    'category': 'Agriculture',
    'summary': 'Quản lý Dữ liệu nền tảng & Luồng Kho cho Trang trại (Sprint 1)',
    'description': """
        AgriOne ERP Core Module - Sprint 1:
        - Tùy biến quản lý vật tư và giống.
        - Phân bổ vị trí kho thực địa.
    """,
    'depends': ['base', 'sale_management', 'purchase', 'stock', 'contacts', 'mail', 'account', 'analytic'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/product_category_data.xml',
        'data/product_demo_data.xml',
        'data/stock_location_data.xml',
        'views/product_views.xml',
        'views/stock_location_views.xml',
        'views/farm_batch_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
