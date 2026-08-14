from database import db


class SpecialItem(db.Model):
    __tablename__ = "special_items"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    price = db.Column(
        db.Float,
        nullable=False
    )

    image = db.Column(
        db.String(300),
        nullable=True
    )

    available = db.Column(
        db.Boolean,
        default=True
    )