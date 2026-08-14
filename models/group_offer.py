from database import db

class GroupOffer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, nullable=False)
    offer_title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(500))
    discount = db.Column(db.Float, default=0)
    expiry_date = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Active")