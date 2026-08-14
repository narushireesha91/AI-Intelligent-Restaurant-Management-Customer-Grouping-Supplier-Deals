from flask import Flask, request, redirect, render_template
from database import db
from models.user import User
from models.menu import Menu
from models.cart import Cart
from models.order import Order
from models.order_item import OrderItem
from models.customer_group import CustomerGroup
from models.group_offer import GroupOffer
from models.supplier import Supplier
from models.diet_menu_request import DietMenuRequest
from models.special_item import SpecialItem
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurant.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "restaurant-secret-key"

db.init_app(app)


@app.route("/")
def home():

    menu_items = Menu.query.order_by(
        Menu.id.desc()
    ).all()

    special_items = SpecialItem.query.filter_by(
        available=True
    ).order_by(
        SpecialItem.id.desc()
    ).limit(4).all()

    return render_template(
        "home.html",
        menu_items=menu_items,
        special_items=special_items
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered! <a href='/register'>Go Back</a>"

        hashed_password = generate_password_hash(password)

        user = User(
            name=name,
            email=email,
            password=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            return f"""
            <h2>✅ Login Successful!</h2>
            <h3>Welcome, {user.name}!</h3>
            <a href="/menu">Go to Menu</a>
            """

        return "❌ Invalid email or password! <a href='/login'>Try Again</a>"

    return render_template("login.html")


@app.route("/menu")
def menu():
    menus = Menu.query.all()

    if not menus:
        sample_items = [
            Menu(
                name="Chicken Biryani",
                category="Main Course",
                price=180,
                description="Delicious chicken biryani"
            ),
            Menu(
                name="Veg Fried Rice",
                category="Main Course",
                price=120,
                description="Fresh vegetable fried rice"
            ),
            Menu(
                name="Paneer Butter Masala",
                category="Main Course",
                price=160,
                description="Creamy paneer curry"
            ),
            Menu(
                name="Gulab Jamun",
                category="Dessert",
                price=60,
                description="Sweet Indian dessert"
            )
        ]

        db.session.add_all(sample_items)
        db.session.commit()

        menus = Menu.query.all()

    return render_template("menu.html", menus=menus)


@app.route("/cart")
def cart():
    user_id = 1

    cart_items = Cart.query.filter_by(user_id=user_id).all()

    total = 0

    for item in cart_items:
        menu_item = Menu.query.get(item.menu_id)

        if menu_item:
            item.menu = menu_item
            total += menu_item.price * item.quantity

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )
@app.route("/add-to-cart/<int:menu_id>", methods=["POST"])
def add_to_cart(menu_id):
    user_id = 1

    menu_item = Menu.query.get_or_404(menu_id)

    cart_item = Cart.query.filter_by(
        user_id=user_id,
        menu_id=menu_id
    ).first()

    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = Cart(
            user_id=user_id,
            menu_id=menu_id,
            quantity=1
        )
        db.session.add(cart_item)

    db.session.commit()

    return redirect("/cart")
@app.route("/checkout")
def checkout():
    user_id = 1

    cart_items = Cart.query.filter_by(user_id=user_id).all()

    subtotal = 0

    for item in cart_items:
        menu_item = Menu.query.get(item.menu_id)

        if menu_item:
            item.menu = menu_item
            subtotal += menu_item.price * item.quantity

    tax = subtotal * 0.05
    total = subtotal + tax

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        subtotal=subtotal,
        tax=tax,
        total=total
    )  
@app.route("/place-order", methods=["POST"])
def place_order():
    user_id = 1

    cart_items = Cart.query.filter_by(user_id=user_id).all()

    if not cart_items:
        return "Cart is empty! <a href='/menu'>Go to Menu</a>"

    subtotal = 0

    for item in cart_items:
        menu_item = Menu.query.get(item.menu_id)

        if menu_item:
            subtotal += menu_item.price * item.quantity

    tax = subtotal * 0.05
    total = subtotal + tax

    order = Order(
        user_id=user_id,
        total_amount=total,
        status="Placed"
    )

    db.session.add(order)
    db.session.flush()

    for item in cart_items:

        order_item = OrderItem(
            order_id=order.id,
            user_id=user_id,
            menu_id=item.menu_id,
            quantity=item.quantity
        )

        db.session.add(order_item)
        db.session.delete(item)

    db.session.commit()

    return render_template(
        "order_confirmation.html",
        order=order,
        total=total
    )
@app.route("/orders")
def orders():
    user_id = 1

    orders = Order.query.filter_by(user_id=user_id).order_by(
        Order.id.desc()
    ).all()

    return render_template(
        "order_history.html",
        orders=orders
    )
@app.route("/admin")
def admin():
    menus = Menu.query.all()

    return render_template(
        "admin.html",
        menus=menus
    )
@app.route("/admin/delete-menu/<int:menu_id>", methods=["POST"])
def delete_menu(menu_id):
    menu_item = Menu.query.get_or_404(menu_id)

    db.session.delete(menu_item)
    db.session.commit()

    return redirect("/admin")    
def get_food_image(name):
    name = name.lower().strip()

    if "biryani" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Chicken_Biryani.jpg"

    elif "chicken 65" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Chicken_65_(Dish).jpg"

    elif "chicken" in name:
        return "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398"

    elif "mutton" in name:
        return "https://images.unsplash.com/photo-1545247181-516773cae754"

    elif "egg rice" in name or "egg fried rice" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Egg_fried_rice.jpg"

    elif "fried rice" in name or "veg rice" in name:
        return "https://images.unsplash.com/photo-1603133872878-684f208fb84b"

    elif "paneer" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Paneer_Butter_Masala_4.jpg"

    elif "chapati" in name or "roti" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Chapathi.jpg"

    elif "puri" in name or "poori" in name:
        return "https://images.unsplash.com/photo-1601050690597-df0568f70950"

    elif "idli" in name or "idly" in name:
        return "https://images.unsplash.com/photo-1589301760014-d929f3979dbc"

    elif "dosa" in name:
        return "https://images.unsplash.com/photo-1630383249896-424e482df921"

    elif "vada" in name:
        return "https://images.unsplash.com/photo-1601050690117-94f5f6fa8bd7"

    elif "upma" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Upma..JPG"

    elif "pongal" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Venpongal.jpg"

    elif "pulihora" in name or "tamarind rice" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Pulihora.jpg"

    elif "maggi" in name or "maggie" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Maggi_noodles.jpg"

    elif "noodles" in name:
        return "https://images.unsplash.com/photo-1557872943-16a5ac26437e"

    elif "pasta" in name:
        return "https://images.unsplash.com/photo-1473093295043-cdd812d0e601"

    elif "gulab jamun" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Gulab_Jamuns.jpg"

    elif "ice cream" in name:
        return "https://images.unsplash.com/photo-1563805042-7684c019e1cb"

    elif "salad" in name:
        return "https://images.unsplash.com/photo-1512621776951-a57141f2eefd"

    elif "oats" in name:
        return "https://images.unsplash.com/photo-1517673400267-0251440c45dc"

    elif "grilled chicken" in name:
        return "https://images.unsplash.com/photo-1532550907401-a500c9a57435"

    elif "brown rice" in name:
        return "https://images.unsplash.com/photo-1516684732162-798a0062be99"
    elif "rice" in name and "fried" not in name:
        return "https://images.unsplash.com/photo-1536304993881-ff6e9eefa2a6"

    elif "dal" in name or "daal" in name:
        return "https://images.unsplash.com/photo-1546833999-b9f581a1996d"

    elif "sambar" in name:
        return "https://images.unsplash.com/photo-1601050690597-df0568f70950"

    elif "rasam" in name:
        return "https://images.unsplash.com/photo-1601050690117-94f5f6fa8bd7"

    elif "curd rice" in name:
        return "https://images.unsplash.com/photo-1512058564366-18510be2db19"

    elif "lemon rice" in name:
        return "https://images.unsplash.com/photo-1512058564366-18510be2db19"

    elif "veg curry" in name or "vegetable curry" in name:
        return "https://images.unsplash.com/photo-1601050690597-df0568f70950"

    elif "chicken curry" in name:
        return "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398"

    elif "mutton curry" in name:
        return "https://images.unsplash.com/photo-1545247181-516773cae754"    
    elif "burger" in name:
        return "https://images.unsplash.com/photo-1568901346375-23c9450c58cd"

    elif "noodles" in name:
        return "https://images.unsplash.com/photo-1557872943-16a5ac26437e"

    elif "french fries" in name or "fries" in name:
        return "https://images.unsplash.com/photo-1573080496219-bb080dd4f877"

    elif "curd rice" in name:
        return "https://images.unsplash.com/photo-1601050690597-df0568f70950"

    elif "lemon rice" in name:
        return "https://images.unsplash.com/photo-1512058564366-18510be2db19"

    elif "gobi rice" in name or "gobi fried rice" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Cauliflower_fried_rice.jpg"

    elif "egg rice" in name or "egg fried rice" in name:
        return "https://commons.wikimedia.org/wiki/Special:Redirect/file/Egg_fried_rice.jpg"

    elif "fried rice" in name or "veg rice" in name:
        return "https://images.unsplash.com/photo-1603133872878-684f208fb84b"
    elif "sprouts" in name:
        return "https://images.unsplash.com/photo-1540420773420-3366772f4999"

    elif "vegetable soup" in name or "veg soup" in name:
        return "https://images.unsplash.com/photo-1547592180-85f173990554"

    elif "boiled eggs" in name or "boiled egg" in name:
        return "https://images.unsplash.com/photo-1582169296194-e4d644c48063"    
    else:
        return None
@app.route("/admin/add-menu", methods=["POST"])
def add_menu():
    name = request.form["name"]
    category = request.form["category"]
    price = float(request.form["price"])
    description = request.form["description"]

    image = get_food_image(name)

    new_item = Menu(
        name=name,
        category=category,
        price=price,
        description=description,
        image=image
    )

    db.session.add(new_item)
    db.session.commit()

    return redirect("/menu")
@app.route("/admin/edit-menu/<int:menu_id>")
def edit_menu(menu_id):
    item = Menu.query.get_or_404(menu_id)

    return render_template(
        "edit_menu.html",
        item=item
    )


@app.route("/admin/edit-menu/<int:menu_id>", methods=["POST"])
def update_menu(menu_id):
    item = Menu.query.get_or_404(menu_id)

    item.name = request.form["name"]
    item.category = request.form["category"]
    item.price = float(request.form["price"])
    item.description = request.form["description"]
    item.image = request.form["image"]

    db.session.commit()

    return redirect("/admin")
@app.route("/customer-groups")
def customer_groups():

    groups = []

    menu_items = Menu.query.all()

    for item in menu_items:

        customers = OrderItem.query.filter_by(
            menu_id=item.id
        ).all()

        user_ids = list(set(
            customer.user_id for customer in customers
        ))

        if user_ids:

            group = CustomerGroup.query.filter_by(
                menu_id=item.id
            ).first()

            if not group:
                group = CustomerGroup(
                    menu_id=item.id,
                    group_name=f"{item.name} Customers",
                    customer_count=len(user_ids)
                )

                db.session.add(group)

            else:
                group.customer_count = len(user_ids)

            groups.append({
                "name": item.name,
                "customers": len(user_ids)
            })

    db.session.commit()

    return render_template(
        "customer_groups.html",
        groups=groups
    )
@app.route("/my-groups")
def my_groups():

    user_id = 1

    my_groups = []

    groups = CustomerGroup.query.all()

    for group in groups:

        customers = OrderItem.query.filter_by(
            menu_id=group.menu_id,
            user_id=user_id
        ).first()

        if customers:

            my_groups.append(group)

    return render_template(
        "my_groups.html",
        groups=my_groups
    )
@app.route("/admin/group-offers")
def admin_group_offers():

    groups = CustomerGroup.query.all()

    offers = GroupOffer.query.order_by(
        GroupOffer.id.desc()
    ).all()

    return render_template(
        "admin_group_offers.html",
        groups=groups,
        offers=offers
    ) 
@app.route("/admin/group-offers/add", methods=["POST"])
def add_group_offer():

    group_id = request.form["group_id"]
    offer_title = request.form["offer_title"]
    description = request.form["description"]
    discount = float(request.form["discount"])
    expiry_date = request.form["expiry_date"]

    offer = GroupOffer(
        group_id=group_id,
        offer_title=offer_title,
        description=description,
        discount=discount,
        expiry_date=expiry_date,
        status="Active"
    )

    db.session.add(offer)
    db.session.commit()

    return redirect("/admin/group-offers")    
@app.route("/group-offers")
def group_offers():

    user_id = 1

    my_group_ids = []

    groups = CustomerGroup.query.all()

    for group in groups:
        customer = OrderItem.query.filter_by(
            menu_id=group.menu_id,
            user_id=user_id
        ).first()

        if customer:
            my_group_ids.append(group.id)

    offers = GroupOffer.query.filter(
        GroupOffer.group_id.in_(my_group_ids),
        GroupOffer.status == "Active"
    ).order_by(
        GroupOffer.id.desc()
    ).all()

    return render_template(
        "customer_offer.html",
        offers=offers
    )  
@app.route("/supplier")
def supplier():
    suppliers = Supplier.query.order_by(
        Supplier.id.desc()
    ).all()

    return render_template(
        "supplier.html",
        suppliers=suppliers
    )
@app.route("/supplier/add", methods=["POST"])
def add_supplier():
    name = request.form["name"]
    email = request.form["email"]
    product_name = request.form["product_name"]
    description = request.form["description"]
    price = float(request.form["price"])

    supplier = Supplier(
        name=name,
        email=email,
        product_name=product_name,
        description=description,
        price=price,
        status="Pending"
    )

    db.session.add(supplier)
    db.session.commit()

    return redirect("/supplier")
@app.route("/supplier-deals")
def supplier_deals():

    suppliers = Supplier.query.filter_by(
        status="Approved"
    ).order_by(
        Supplier.id.desc()
    ).all()

    return render_template(
        "supplier_deals.html",
        suppliers=suppliers
    )    
@app.route("/admin/suppliers")
def admin_suppliers():

    suppliers = Supplier.query.order_by(
        Supplier.id.desc()
    ).all()

    return render_template(
        "admin_supplier.html",
        suppliers=suppliers
    )
@app.route("/admin/supplier/<int:supplier_id>/approve", methods=["POST"])
def approve_supplier(supplier_id):

    supplier = Supplier.query.get_or_404(supplier_id)

    supplier.status = "Approved"

    db.session.commit()

    return redirect("/admin/suppliers")
@app.route("/admin/supplier/<int:supplier_id>/reject", methods=["POST"])
def reject_supplier(supplier_id):

    supplier = Supplier.query.get_or_404(supplier_id)

    supplier.status = "Rejected"

    db.session.commit()

    return redirect("/admin/suppliers")
print(app.url_map)      
@app.route("/diet-menu-request", methods=["GET", "POST"])
def diet_menu_request():

    if request.method == "POST":

        user_id = 1

        preference = request.form["preference"]
        health_goal = request.form["health_goal"]
        description = request.form["description"]

        request_data = DietMenuRequest(
            user_id=user_id,
            preference=preference,
            health_goal=health_goal,
            description=description,
            status="Pending"
        )

        db.session.add(request_data)
        db.session.commit()

        return """
        <h2>🥗 Diet Menu Request Submitted Successfully!</h2>
        <p>Status: Pending</p>
        <a href="/menu">Back to Menu</a>
        """

    return render_template("diet_menu_request.html")
@app.route("/admin/diet-menu")
def admin_diet_menu():

    requests = DietMenuRequest.query.order_by(
        DietMenuRequest.id.desc()
    ).all()

    return render_template(
        "admin_diet_menu.html",
        requests=requests
    )


@app.route("/admin/diet-menu/<int:request_id>/approve", methods=["POST"])
def approve_diet_menu(request_id):

    request_data = DietMenuRequest.query.get_or_404(request_id)

    request_data.status = "Approved"
    request_data.diet_plan = (
        "Recommended Diet Plan: "
        "Healthy breakfast, balanced lunch, "
        "light dinner and adequate water intake."
    )

    db.session.commit()

    return redirect("/admin/diet-menu")


@app.route("/admin/diet-menu/<int:request_id>/reject", methods=["POST"])
def reject_diet_menu(request_id):

    request_data = DietMenuRequest.query.get_or_404(request_id)

    request_data.status = "Rejected"

    db.session.commit()

    return redirect("/admin/diet-menu") 
@app.route("/my-diet-menu")
def my_diet_menu():

    user_id = 1

    requests = DietMenuRequest.query.filter_by(
        user_id=user_id
    ).order_by(
        DietMenuRequest.id.desc()
    ).all()

    return render_template(
        "my_diet_menu.html",
        requests=requests
    )  
@app.route("/admin/special-items")
def admin_special_items():

    items = SpecialItem.query.order_by(
        SpecialItem.id.desc()
    ).all()

    return render_template(
        "admin_special_items.html",
        items=items
    )  
@app.route("/admin/special-items/add", methods=["POST"])
def add_special_item():

    name = request.form["name"]
    description = request.form["description"]
    price = float(request.form["price"])
    image = request.form.get("image")

    item = SpecialItem(
        name=name,
        description=description,
        price=price,
        image=image,
        available=True
    )

    db.session.add(item)
    db.session.commit()

    return redirect("/admin/special-items")  
@app.route("/special-items")
def special_items():

    items = SpecialItem.query.filter_by(
        available=True
    ).order_by(
        SpecialItem.id.desc()
    ).all()

    return render_template(
        "special_items.html",
        items=items
    )             
if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)