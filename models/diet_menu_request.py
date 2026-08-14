from database import db


class DietMenuRequest(db.Model):
    __tablename__ = "diet_menu_requests"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    preference = db.Column(
        db.String(100),
        nullable=False
    )

    health_goal = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )

    diet_plan = db.Column(
        db.Text,
        nullable=True
    )