{
    "name": "Sale Custom Action",
    'version': "19.0.1.0",
    "summary": "Add custom action button with wizard in Sales Order",
    "category": "Sales",
    "depends": ["sale_management"],
    "data": [
        "security/ir.model.access.csv",
        "views/sale_order_line.xml",
        "wizard/show_details_lines.xml",
    ],
    "installable": True,
    "application": False,
}
