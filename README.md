AI Intelligent Restaurant Management, Customer Grouping & Supplier Deals System

A full-stack restaurant management system built with Python and Flask to manage restaurant operations, customer grouping, personalized offers, diet-menu requests, orders, and supplier deals.

Features

- 🍽️ Restaurant menu management
- 🛒 Cart and checkout
- 📦 Order placement and order history
- 👥 Customer grouping based on ordering activity
- 🎁 Group-specific offers
- 🥗 Diet menu request and approval workflow
- 🤝 Supplier product and deal management
- ✅ Supplier approval/rejection workflow
- 👨‍💼 Admin management
- 🔐 User registration and login
- ⭐ Special offers management
- 🏠 Responsive restaurant home page

Technology Stack

- Python
- Flask
- SQLAlchemy
- SQLite
- HTML5
- CSS3
- Jinja2

Project Modules

Customer

- Browse menu
- Add items to cart
- Checkout and place orders
- View order history
- Join/view customer groups
- View personalized group offers
- Submit diet-menu requests

Admin

- Manage menu items
- Manage special offers
- Manage customer groups
- Manage group offers
- Review diet-menu requests
- Approve or reject supplier products

Supplier

- Submit products and deals
- View submitted products
- Track approval status
- View approved supplier deals

Project Workflow

Customer → Menu → Cart → Checkout → Order

Customer Orders → Customer Grouping → Personalized Group Offers

Supplier → Product Submission → Admin Review → Approve/Reject → Supplier Deals

Installation

pip install -r requirments.txt

Run the Application

python app.py

Then open the local Flask application in your browser.

Future Enhancements

- AI/ML-based customer segmentation
- Online payment integration
- Email/SMS notifications
- Supplier price comparison
- Sales and revenue analytics
- Cloud database deployment
