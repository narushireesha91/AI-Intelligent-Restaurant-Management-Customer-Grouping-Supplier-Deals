from database import db


class CustomerGroup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    menu_id = db.Column(db.Integer, nullable=False)
    group_name = db.Column(db.String(100), nullable=False)
    customer_count = db.Column(db.Integer, default=0)