from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import re
from markupsafe import Markup, escape
import os
import secrets
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from database import DatabaseManager
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Configure upload folder
UPLOAD_FOLDER = 'static/images'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize database manager
db = DatabaseManager()

# Make datetime available in templates
@app.context_processor
def inject_datetime():
    return {'datetime': datetime, 'now': datetime.now()}

# Make categories available in all templates (for base.html footer/nav)
@app.context_processor
def inject_categories():
    return {'categories': db.get_category_names()}

# Legacy data has been removed.
# All data is now managed by the DatabaseManager via the 'db' object.


# Admin credentials (in a real app, this would be stored securely in a database)
admin_users = {
    "admin@noracarparts.com": {
        "password": "admin123", # This would be hashed in a real application
        "name": "Admin User"
    }
}

def get_client_ip():
    """Get the client's IP address."""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr


@app.route('/products')
def all_products():
    return render_template('products.html', products=db.products.values(), categories=db.get_category_names())

# Helper functions
def get_cart():
    if "cart" not in session:
        session["cart"] = {}
    return session["cart"]


def get_cart_total():
    cart = get_cart()
    total = 0
    for product_id, quantity in cart.items():
        product_id = int(product_id)
        if product_id in db.products:
            total += db.products[product_id].price * quantity
    return total


# Routes
@app.route("/")
def index():
    featured_products = list(db.products.values())[:4]
    return render_template(
        "index.html", products=featured_products, categories=db.get_category_names()
    )

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = db.products.get(product_id)
    if not product:
        flash("Product not found", "error")
        return redirect(url_for("index"))
    return render_template("product.html", product=product, products=db.products, categories=db.get_category_names())


@app.route("/category/<category_name>")
def category(category_name):
    category_products = db.get_products_by_category(category_name)
    return render_template(
        "category.html",
        category=category_name,
        products=category_products,
        categories=db.get_category_names(),
    )


@app.route("/cart")
def cart():
    cart_items = {}
    cart = get_cart()
    for product_id, quantity in cart.items():
        product_id = int(product_id)
        if product_id in db.products:
            product = db.products[product_id]
            cart_items[product_id] = {
                "product": product,
                "quantity": quantity,
                "subtotal": product.price * quantity,
            }
    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=get_cart_total(),
        categories=db.get_category_names(),
    )


@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    cart = get_cart()
    quantity = int(request.form.get("quantity", 1))

    if str(product_id) in cart:
        cart[str(product_id)] += quantity
    else:
        cart[str(product_id)] = quantity

    session["cart"] = cart
    flash("Product added to cart!", "success")
    return redirect(url_for("cart"))


@app.route("/remove_from_cart/<int:product_id>")
def remove_from_cart(product_id):
    cart = get_cart()
    if str(product_id) in cart:
        del cart[str(product_id)]
        session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/update_cart", methods=["POST"])
def update_cart():
    cart = get_cart()
    for product_id, quantity in request.form.items():
        if product_id.isdigit() and quantity.isdigit():
            quantity = int(quantity)
            if quantity > 0:
                cart[product_id] = quantity
            elif product_id in cart:
                del cart[product_id]

    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/checkout")
def checkout():
    cart_items = {}
    cart = get_cart()
    for product_id, quantity in cart.items():
        product_id = int(product_id)
        if product_id in db.products:
            product = db.products[product_id]
            cart_items[product_id] = {
                "product": product,
                "quantity": quantity,
                "subtotal": product.price * quantity,
            }
    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total=get_cart_total(),
        categories=db.get_category_names(),
    )


@app.route("/process_payment", methods=["POST"])
def process_payment():
    payment_method = request.form.get("payment_method")

    # Here you would integrate with the payment gateway
    # For Mobile Money or Visa card processing

    # For demonstration purposes:
    flash(f"Payment processed successfully with {payment_method}!", "success")
    session["cart"] = {}  # Clear the cart
    return redirect(url_for("order_confirmation"))


@app.route("/order_confirmation")
def order_confirmation():
    return render_template("order_confirmation.html", categories=db.get_category_names())


@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect(url_for("index"))

    category = request.args.get("category")
    brand = request.args.get("brand")
    in_stock = request.args.get("in_stock")
    min_price = request.args.get("min_price")
    max_price = request.args.get("max_price")
    sort = request.args.get("sort", "relevance")
    page = int(request.args.get("page", 1))
    per_page = 12

    results = [
        p for p in db.products.values() if (q.lower() in p.name.lower() or q.lower() in p.description.lower())
    ]

    if category:
        results = [p for p in results if p.category == category]
    if brand:
        results = [p for p in results if (p.brand or "").lower() == brand.lower()]
    if in_stock == "true":
        results = [p for p in results if p.in_stock]
    try:
        if min_price:
            mn = float(min_price)
            results = [p for p in results if p.price >= mn]
    except ValueError:
        pass
    try:
        if max_price:
            mx = float(max_price)
            results = [p for p in results if p.price <= mx]
    except ValueError:
        pass

    if sort == "price_asc":
        results = sorted(results, key=lambda p: p.price)
    elif sort == "price_desc":
        results = sorted(results, key=lambda p: p.price, reverse=True)
    elif sort == "name_asc":
        results = sorted(results, key=lambda p: p.name.lower())

    total = len(results)
    start = (page - 1) * per_page
    end = start + per_page
    paginated = results[start:end]
    total_pages = max(1, (total + per_page - 1) // per_page)

    brands = sorted(set((p.brand or "") for p in db.products.values() if p.brand))
    categories_names = db.get_category_names()
    return render_template(
        "search_results.html",
        query=q,
        products=paginated,
        categories=categories_names,
        brands=brands,
        page=page,
        total_pages=total_pages,
        total=total,
        active_category=category,
        active_brand=brand,
        active_in_stock=(in_stock == "true"),
        min_price=min_price,
        max_price=max_price,
        sort=sort,
    )


@app.template_filter("currency")
def format_currency(value):
    return f"GH₵ {value:.2f}"


@app.template_filter("highlight")
def highlight(text, q):
    if not q:
        return text
    s = escape(str(text))
    pattern = re.compile(re.escape(q), re.IGNORECASE)
    return Markup(pattern.sub(lambda m: Markup(f"<mark>{m.group(0)}</mark>"), s))


# Contact page
@app.route("/contact")
def contact():
    return render_template("contact.html", categories=db.get_category_names())


# FAQ page
@app.route("/faq")
def faq():
    return render_template("faq.html", categories=db.get_category_names())


# About page
@app.route("/about")
def about():
    return render_template("about.html", categories=db.get_category_names())


# Vehicle Search page
@app.route("/vehicle-search")
def vehicle_search():
    year = request.args.get("year")
    make = request.args.get("make")
    model = request.args.get("model")
    
    # Get all unique years from car models
    years = set()
    current_year = datetime.now().year
    for car in db.car_models.values():
        start = car.year_start
        end = car.year_end if car.year_end else current_year
        for y in range(start, end + 1):
            years.add(y)
    years = sorted(list(years), reverse=True)
    
    products = []
    
    if year and make and model:
        try:
            year_int = int(year)
            # Find matching car model IDs
            matching_model_ids = []
            for car in db.car_models.values():
                end = car.year_end if car.year_end else current_year
                if (car.make == make and 
                    car.model == model and 
                    car.year_start <= year_int <= end):
                    matching_model_ids.append(car.id)
            
            # Filter products
            if matching_model_ids:
                for p in db.products.values():
                    # Check if product is compatible with any of the matching model IDs
                    # p.vehicle_compatibility is a list of IDs
                    p_compat = [int(x) for x in p.vehicle_compatibility]
                    
                    if any(mid in p_compat for mid in matching_model_ids):
                        products.append(p)
        except ValueError:
            pass
            
    # Logic for initial render with selected values
    makes = []
    models = []
    
    if year:
        try:
            y = int(year)
            makes = sorted(list(set(
                c.make for c in db.car_models.values() 
                if c.year_start <= y <= (c.year_end or current_year)
            )))
        except ValueError:
            pass
            
    if year and make:
        try:
            y = int(year)
            models = sorted(list(set(
                c.model for c in db.car_models.values() 
                if c.make == make and c.year_start <= y <= (c.year_end or current_year)
            )))
        except ValueError:
            pass

    return render_template(
        "vehicle_search.html", 
        categories=db.get_category_names(),
        years=years,
        makes=makes,
        models=models,
        selected_year=year,
        selected_make=make,
        selected_model=model,
        products=products
    )


@app.route("/api/vehicle-options")
def vehicle_options():
    type = request.args.get("type")
    year = request.args.get("year")
    
    current_year = datetime.now().year
    
    try:
        year = int(year)
    except (ValueError, TypeError):
        return jsonify([])
        
    if type == "make":
        makes = sorted(list(set(
            c.make for c in db.car_models.values() 
            if c.year_start <= year <= (c.year_end or current_year)
        )))
        return jsonify(makes)
        
    elif type == "model":
        make = request.args.get("make")
        if not make:
            return jsonify([])
            
        models = sorted(list(set(
            c.model for c in db.car_models.values() 
            if c.make == make and c.year_start <= year <= (c.year_end or current_year)
        )))
        return jsonify(models)
        
    return jsonify([])


# Admin routes
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        if email in admin_users and admin_users[email]["password"] == password:
            session["admin"] = True
            session["admin_name"] = admin_users[email]["name"]
            session["admin_email"] = email
            # Log the admin login
            db.log_activity(
                user_email=email,
                activity_type="LOGIN",
                description=f"Admin '{admin_users[email]['name']}' logged in",
                entity_type="ADMIN",
                ip_address=get_client_ip(),
                user_role="ADMIN"
            )
            flash("Login successful!", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            # Log failed login attempt
            db.log_activity(
                user_email=email or "unknown",
                activity_type="LOGIN_FAILED",
                description="Failed admin login attempt",
                entity_type="ADMIN",
                ip_address=get_client_ip(),
                user_role="ADMIN"
            )
            flash("Invalid credentials", "error")
    
    return render_template("admin/login.html", categories=db.get_category_names())


# Admin authentication middleware
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "admin" not in session:
            flash("Please login to access the admin area", "error")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated_function


@app.route("/admin/logout")
def admin_logout():
    admin_email = session.get("admin_email", "unknown")
    admin_name = session.get("admin_name", "Unknown Admin")
    # Log the admin logout
    db.log_activity(
        user_email=admin_email,
        activity_type="LOGOUT",
        description=f"Admin '{admin_name}' logged out",
        entity_type="ADMIN",
        ip_address=get_client_ip(),
        user_role="ADMIN"
    )
    session.pop("admin", None)
    session.pop("admin_name", None)
    session.pop("admin_email", None)
    flash("You have been logged out", "success")
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    low_stock_count = sum(1 for p in db.products.values() if p.quantity <= 10)
    return render_template(
        "admin/dashboard.html", 
        products_count=len(db.products),
        categories_count=len(db.categories),
        car_models_count=len(db.car_models),
        low_stock_count=low_stock_count,
        categories=db.get_category_names()
    )


@app.route("/admin/products")
@admin_required
def admin_products():
    return render_template("admin/products.html", products=db.products.values(), categories=db.get_category_names(), car_models=db.car_models.values())


@app.route("/admin/products/add", methods=["GET", "POST"])
@admin_required
def admin_add_product():
    if request.method == "POST":
        name = request.form.get("name")
        price = float(request.form.get("price", 0))
        description = request.form.get("description")
        category = request.form.get("category")
        image_filename = None
        file = request.files.get("image")
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            file.save(save_path)
            image_filename = filename
        else:
            image_filename = request.form.get("image")
        quantity = int(request.form.get("quantity", 0))
        brand = request.form.get("brand")
        vehicle_compatibility = request.form.getlist("vehicle_compatibility")
        
        if name and price >= 0 and category:
            product = db.add_product(
                name=name,
                price=price,
                description=description,
                category=category,
                image=image_filename,
                quantity=quantity,
                brand=brand,
                vehicle_compatibility=vehicle_compatibility
            )
            # Log the product creation
            admin_email = session.get("admin_email", "unknown")
            db.log_activity(
                user_email=admin_email,
                activity_type="CREATE",
                description=f"Created product '{name}' with price ${price}",
                entity_type="PRODUCT",
                entity_id=product.id if hasattr(product, 'id') else None,
                ip_address=get_client_ip(),
                user_role="ADMIN"
            )
            flash("Product added successfully!", "success")
        else:
            flash("Please fill in all required fields", "error")
        
        return redirect(url_for("admin_products"))
    
    return render_template("admin/product_form.html", categories=db.get_category_names(), car_models=db.car_models.values())


@app.route("/admin/products/edit/<int:product_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_product(product_id):
    if product_id not in db.products:
        flash("Product not found", "error")
        return redirect(url_for("admin_products"))
    
    if request.method == "POST":
        name = request.form.get("name")
        price = float(request.form.get("price", 0))
        description = request.form.get("description")
        category = request.form.get("category")
        image_filename = db.products[product_id].image
        file = request.files.get("image")
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            file.save(save_path)
            image_filename = filename
        else:
            form_image = request.form.get("image")
            if form_image:
                image_filename = form_image
        quantity = int(request.form.get("quantity", 0))
        brand = request.form.get("brand")
        vehicle_compatibility = request.form.getlist("vehicle_compatibility")
        
        if name and price >= 0 and category:
            db.update_product(
                product_id,
                name=name,
                price=price,
                description=description,
                category=category,
                image=image_filename,
                quantity=quantity,
                brand=brand,
                vehicle_compatibility=vehicle_compatibility
            )
            # Log the product update
            admin_email = session.get("admin_email", "unknown")
            db.log_activity(
                user_email=admin_email,
                activity_type="UPDATE",
                description=f"Updated product '{name}' (ID: {product_id}) - Price: ${price}, Quantity: {quantity}",
                entity_type="PRODUCT",
                entity_id=product_id,
                ip_address=get_client_ip(),
                user_role="ADMIN"
            )
            flash("Product updated successfully!", "success")
        else:
            flash("Please fill in all required fields", "error")
        
        return redirect(url_for("admin_products"))
    
    return render_template(
        "admin/product_form.html", 
        product=db.products[product_id],
        categories=db.get_category_names(),
        car_models=db.car_models.values()
    )


@app.route("/admin/products/delete/<int:product_id>")
@admin_required
def admin_delete_product(product_id):
    # Get product name before deleting for logging
    product_name = db.products.get(product_id).name if product_id in db.products else f"Product ID {product_id}"
    
    if db.delete_product(product_id):
        # Log the product deletion
        admin_email = session.get("admin_email", "unknown")
        db.log_activity(
            user_email=admin_email,
            activity_type="DELETE",
            description=f"Deleted product '{product_name}' (ID: {product_id})",
            entity_type="PRODUCT",
            entity_id=product_id,
            ip_address=get_client_ip(),
            user_role="ADMIN"
        )
        flash("Product deleted successfully!", "success")
    else:
        flash("Product not found", "error")
    
    return redirect(url_for("admin_products"))


@app.route("/admin/categories")
@admin_required
def admin_categories():
    return render_template("admin/categories.html", 
                           categories=db.get_category_names(), 
                           admin_categories_list=list(db.categories.values()))


@app.route("/admin/categories/add", methods=["GET", "POST"])
@admin_required
def admin_add_category():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        image = request.form.get("image")
        
        if name:
            # Check if category name already exists
            existing_names = [cat.name.lower() for cat in db.categories.values()]
            if name.lower() not in existing_names:
                category = db.add_category(name, description, image)
                # Log the category creation
                admin_email = session.get("admin_email", "unknown")
                db.log_activity(
                    user_email=admin_email,
                    activity_type="CREATE",
                    description=f"Created category '{name}'",
                    entity_type="CATEGORY",
                    entity_id=category.id if hasattr(category, 'id') else None,
                    ip_address=get_client_ip(),
                    user_role="ADMIN"
                )
                flash("Category added successfully!", "success")
            else:
                flash("Category name already exists", "error")
        else:
            flash("Category name is required", "error")
        
        return redirect(url_for("admin_categories"))
    
    return render_template("admin/category_form.html")


@app.route("/admin/categories/edit/<int:category_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_category(category_id):
    if category_id not in db.categories:
        flash("Category not found", "error")
        return redirect(url_for("admin_categories"))
    
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        image = request.form.get("image")
        
        if name:
            # Check if category name already exists (excluding current category)
            existing_names = [cat.name.lower() for cat in db.categories.values() if cat.id != category_id]
            if name.lower() not in existing_names:
                db.update_category(category_id, name, description, image)
                # Log the category update
                admin_email = session.get("admin_email", "unknown")
                db.log_activity(
                    user_email=admin_email,
                    activity_type="UPDATE",
                    description=f"Updated category '{name}' (ID: {category_id})",
                    entity_type="CATEGORY",
                    entity_id=category_id,
                    ip_address=get_client_ip(),
                    user_role="ADMIN"
                )
                flash("Category updated successfully!", "success")
            else:
                flash("Category name already exists", "error")
        else:
            flash("Category name is required", "error")
        
        return redirect(url_for("admin_categories"))
    
    return render_template("admin/category_form.html", category=db.categories[category_id])


@app.route("/admin/categories/delete/<int:category_id>")
@admin_required
def admin_delete_category(category_id):
    # Get category name before deleting for logging
    category_name = db.categories.get(category_id).name if category_id in db.categories else f"Category ID {category_id}"
    
    if db.delete_category(category_id):
        # Log the category deletion
        admin_email = session.get("admin_email", "unknown")
        db.log_activity(
            user_email=admin_email,
            activity_type="DELETE",
            description=f"Deleted category '{category_name}' (ID: {category_id})",
            entity_type="CATEGORY",
            entity_id=category_id,
            ip_address=get_client_ip(),
            user_role="ADMIN"
        )
        flash("Category deleted successfully!", "success")
    else:
        flash("Category not found", "error")
    
    return redirect(url_for("admin_categories"))


@app.route("/admin/car-models")
@admin_required
def admin_car_models():
    return render_template("admin/car_models.html", car_models=db.car_models.values())


@app.route("/admin/car-models/add", methods=["GET", "POST"])
@admin_required
def admin_add_car_model():
    if request.method == "POST":
        make = request.form.get("make")
        model = request.form.get("model")
        year_start = int(request.form.get("year_start", 0))
        year_end = request.form.get("year_end")
        year_end = int(year_end) if year_end else None
        engine_types = request.form.getlist("engine_types")
        notes = request.form.get("notes")
        
        if make and model and year_start:
            db.add_car_model(
                make=make,
                model=model,
                year_start=year_start,
                year_end=year_end,
                engine_types=engine_types,
                notes=notes
            )
            flash("Car model added successfully!", "success")
        else:
            flash("Please fill in all required fields", "error")
        
        return redirect(url_for("admin_car_models"))
    
    return render_template("admin/car_model_form.html")


@app.route("/admin/car-models/edit/<int:model_id>", methods=["GET", "POST"])
@admin_required
def admin_edit_car_model(model_id):
    if model_id not in db.car_models:
        flash("Car model not found", "error")
        return redirect(url_for("admin_car_models"))
    
    if request.method == "POST":
        make = request.form.get("make")
        model = request.form.get("model")
        year_start = int(request.form.get("year_start", 0))
        year_end = request.form.get("year_end")
        year_end = int(year_end) if year_end else None
        engine_types = request.form.getlist("engine_types")
        notes = request.form.get("notes")
        
        if make and model and year_start:
            db.update_car_model(
                model_id,
                make=make,
                model=model,
                year_start=year_start,
                year_end=year_end,
                engine_types=engine_types,
                notes=notes
            )
            flash("Car model updated successfully!", "success")
        else:
            flash("Please fill in all required fields", "error")
        
        return redirect(url_for("admin_car_models"))
    
    return render_template("admin/car_model_form.html", car_model=db.car_models[model_id])


@app.route("/admin/car-models/delete/<int:model_id>")
@admin_required
def admin_delete_car_model(model_id):
    if db.delete_car_model(model_id):
        flash("Car model deleted successfully!", "success")
    else:
        flash("Car model not found", "error")
    
    return redirect(url_for("admin_car_models"))


@app.route("/admin/inventory")
@admin_required
def admin_inventory():
    # Count products by stock status
    products_list = list(db.products.values())
    in_stock_count = sum(1 for p in products_list if p.quantity > 10)
    low_stock_count = sum(1 for p in products_list if 0 < p.quantity <= 10)
    out_of_stock_count = sum(1 for p in products_list if p.quantity == 0)
    
    return render_template(
        "admin/inventory.html", 
        products=products_list,
        total_products=len(products_list),
        in_stock_count=in_stock_count,
        low_stock_count=low_stock_count,
        out_of_stock_count=out_of_stock_count,
        categories=db.get_category_names()
    )


@app.route("/admin/inventory/update", methods=["POST"])
@admin_required
def admin_update_inventory():
    try:
        product_id = int(request.form.get("product_id"))
        quantity = int(request.form.get("stock_quantity"))
        
        if product_id in db.products:
            db.update_product(product_id, quantity=quantity)
            # Return JSON response for AJAX requests
            return jsonify({
                "success": True,
                "new_quantity": quantity,
                "product_id": product_id
            })
        return jsonify({"success": False, "error": "Product not found"}), 404
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/admin/inventory/bulk-update", methods=["POST"])
@admin_required
def admin_bulk_update_inventory():
    action = request.form.get("action")
    quantity = int(request.form.get("quantity"))
    product_ids = request.form.getlist("product_ids[]")
    
    for product_id in product_ids:
        product_id = int(product_id)
        if product_id in db.products:
            current_quantity = db.products[product_id].quantity
            
            if action == "set":
                new_quantity = quantity
            elif action == "add":
                new_quantity = current_quantity + quantity
            elif action == "subtract":
                new_quantity = max(0, current_quantity - quantity)
            else:
                continue
            
            db.update_product(product_id, quantity=new_quantity)
    
    flash("Bulk inventory update completed successfully!", "success")
    return redirect(url_for("admin_inventory"))


@app.route("/admin/activity-logs")
@admin_required
def admin_activity_logs():
    """Display recent activity logs for admin users."""
    page = request.args.get('page', 1, type=int)
    items_per_page = 50
    offset = (page - 1) * items_per_page
    
    # Get activity logs
    logs = db.get_activity_logs(limit=items_per_page, offset=offset)
    total_count = db.get_activity_logs_count()
    total_pages = (total_count + items_per_page - 1) // items_per_page
    
    return render_template(
        "admin/activity_logs.html",
        logs=logs,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
        categories=db.get_category_names()
    )




# User Authentication Routes



# User Authentication Routes
@app.route("/login", methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        # Basic validation (in a real app, you'd check against a database)
        if email and password:
            # For demo purposes, accept any email/password combination
            session["user_logged_in"] = True
            session["user_email"] = email
            # Log the user login
            db.log_activity(
                user_email=email,
                activity_type="LOGIN",
                description=f"User logged in",
                entity_type="USER",
                ip_address=get_client_ip(),
                user_role="USER"
            )
            flash("Login successful!", "success")
            return redirect(url_for("index"))
        else:
            # Log failed login attempt
            db.log_activity(
                user_email=email or "unknown",
                activity_type="LOGIN_FAILED",
                description="Failed user login attempt",
                entity_type="USER",
                ip_address=get_client_ip(),
                user_role="USER"
            )
            flash("Please enter both email and password", "error")
    
    return render_template("login.html", categories=db.get_category_names())

@app.route("/register", methods=["GET", "POST"])
def user_register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        
        # Basic validation
        if email and password and first_name and last_name:
            # For demo purposes, just set session
            session["user_logged_in"] = True
            session["user_email"] = email
            session["user_name"] = f"{first_name} {last_name}"
            # Log the user registration
            db.log_activity(
                user_email=email,
                activity_type="REGISTER",
                description=f"User registered: {first_name} {last_name}",
                entity_type="USER",
                ip_address=get_client_ip(),
                user_role="USER"
            )
            flash("Registration successful!", "success")
            return redirect(url_for("index"))
        else:
            flash("Please fill in all required fields", "error")
    
    return render_template("register.html", categories=db.get_category_names())

@app.route("/logout")
def user_logout():
    user_email = session.get("user_email", "unknown")
    # Log the user logout
    db.log_activity(
        user_email=user_email,
        activity_type="LOGOUT",
        description="User logged out",
        entity_type="USER",
        ip_address=get_client_ip(),
        user_role="USER"
    )
    session.pop("user_logged_in", None)
    session.pop("user_email", None)
    session.pop("user_name", None)
    flash("You have been logged out", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, port=5006)
