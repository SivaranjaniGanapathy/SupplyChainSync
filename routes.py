import logging
import os
import uuid
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from app import app, db
from models import User, Product, Inventory, Order, OrderItem, Notification, Role, OrderStatus
from forms import LoginForm, RegistrationForm, ProductForm, InventoryUpdateForm, OrderForm, OrderItemForm
from utils import requires_role, generate_order_number, notify_user

logger = logging.getLogger(__name__)

# Home route
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('login.html', form=LoginForm())

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome, {user.username}!', 'success')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Login failed. Please check your username and password.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data,
            company_name=form.company_name.data
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# Dashboard route
@app.route('/dashboard')
@login_required
def dashboard():
    role = current_user.role
    
    if role == Role.CUSTOMER:
        # Get customer's orders
        orders = Order.query.filter_by(customer_id=current_user.id).order_by(Order.created_at.desc()).limit(5).all()
        return render_template('customer/dashboard.html', orders=orders)
    
    elif role == Role.RETAILER:
        # Get retailer's inventory and orders
        inventory = Inventory.query.filter_by(user_id=current_user.id).all()
        low_stock = [inv for inv in inventory if inv.quantity <= inv.min_stock_level]
        orders = Order.query.filter_by(supplier_id=current_user.id).order_by(Order.created_at.desc()).limit(5).all()
        return render_template('retailer/dashboard.html', inventory=inventory, low_stock=low_stock, orders=orders)
    
    elif role == Role.WHOLESALER:
        # Get wholesaler's inventory and orders
        inventory = Inventory.query.filter_by(user_id=current_user.id).all()
        low_stock = [inv for inv in inventory if inv.quantity <= inv.min_stock_level]
        orders = Order.query.filter_by(supplier_id=current_user.id).order_by(Order.created_at.desc()).limit(5).all()
        return render_template('wholesaler/dashboard.html', inventory=inventory, low_stock=low_stock, orders=orders)
    
    elif role == Role.MANUFACTURER:
        # Get manufacturer's inventory and orders
        inventory = Inventory.query.filter_by(user_id=current_user.id).all()
        # Create a list of inventory items with low stock
        low_stock = [item for item in inventory if item.quantity <= item.min_stock_level]
        orders = Order.query.filter_by(supplier_id=current_user.id).order_by(Order.created_at.desc()).limit(5).all()
        products = Product.query.order_by(Product.created_at.desc()).limit(5).all()
        return render_template('manufacturer/dashboard.html', inventory=inventory, low_stock=low_stock, orders=orders, products=products)
    
    return render_template('dashboard.html')

# Inventory routes
@app.route('/inventory')
@login_required
@requires_role([Role.RETAILER, Role.WHOLESALER, Role.MANUFACTURER])
def inventory():
    inventory_items = (Inventory.query
                      .filter_by(user_id=current_user.id)
                      .join(Product)
                      .all())
    
    form = InventoryUpdateForm()  # Pass an empty form for CSRF token generation
    
    if current_user.role == Role.RETAILER:
        return render_template('retailer/inventory.html', inventory=inventory_items, form=form)
    elif current_user.role == Role.WHOLESALER:
        return render_template('wholesaler/inventory.html', inventory=inventory_items, form=form)
    elif current_user.role == Role.MANUFACTURER:
        return render_template('manufacturer/inventory.html', inventory=inventory_items, form=form)

@app.route('/inventory/update', methods=['POST'])
@login_required
@requires_role([Role.RETAILER, Role.WHOLESALER, Role.MANUFACTURER])
def update_inventory():
    form = InventoryUpdateForm()
    
    # Debug info
    print(f"Form data: {request.form}")
    print(f"Is form valid: {form.validate_on_submit()}")
    if not form.validate_on_submit():
        print(f"Form errors: {form.errors}")
    
    if form.validate_on_submit():
        inventory_item = Inventory.query.filter_by(
            user_id=current_user.id, 
            product_id=form.product_id.data
        ).first()
        
        print(f"User ID: {current_user.id}")
        print(f"Product ID: {form.product_id.data}")
        print(f"Existing inventory item: {inventory_item}")
        
        if inventory_item:
            inventory_item.quantity = form.quantity.data
            inventory_item.min_stock_level = form.min_stock_level.data
            db.session.commit()
            flash('Inventory updated successfully!', 'success')
        else:
            # Create new inventory entry
            inventory_item = Inventory(
                user_id=current_user.id,
                product_id=form.product_id.data,
                quantity=form.quantity.data,
                min_stock_level=form.min_stock_level.data
            )
            db.session.add(inventory_item)
            db.session.commit()
            print(f"Added new inventory item: {inventory_item}")
            flash('Product added to inventory!', 'success')
        
        return redirect(url_for('inventory'))
    
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"Error in {getattr(form, field).label.text}: {error}", 'danger')
    
    return redirect(url_for('inventory'))

# Product routes
@app.route('/products')
@login_required
def products():
    products = Product.query.all()
    form = InventoryUpdateForm()  # Pass an empty form for CSRF token generation
    return render_template('products.html', products=products, form=form)

@app.route('/manufacturer/products')
@login_required
@requires_role([Role.MANUFACTURER])
def manufacturer_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('manufacturer/products.html', products=products)

@app.route('/products/add', methods=['GET', 'POST'])
@login_required
@requires_role([Role.MANUFACTURER])
def add_product():
    form = ProductForm()
    
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            sku=form.sku.data,
            category=form.category.data,
            size=form.size.data,
            color=form.color.data,
            pattern=form.pattern.data,
            gender=form.gender.data,
            price=form.price.data
        )
        
        # Handle image upload if provided
        if form.image.data:
            image_file = form.image.data
            filename = secure_filename(f"{uuid.uuid4()}_{image_file.filename}")
            upload_folder = os.path.join('static', 'uploads', 'products')
            
            # Ensure upload directory exists
            os.makedirs(upload_folder, exist_ok=True)
            
            # Save the file
            image_path = os.path.join(upload_folder, filename)
            image_file.save(image_path)
            
            # Store the relative path in the database
            product.image_path = os.path.join('uploads', 'products', filename)
        
        db.session.add(product)
        db.session.commit()
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('products'))
    
    return render_template('products_add.html', form=form)

@app.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
@requires_role([Role.MANUFACTURER])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    form.product_id = product_id  # Set product_id for SKU validation
    
    if form.validate_on_submit():
        # Update product details
        product.name = form.name.data
        product.description = form.description.data
        product.sku = form.sku.data
        product.category = form.category.data
        product.size = form.size.data
        product.color = form.color.data
        product.pattern = form.pattern.data
        product.gender = form.gender.data
        product.price = form.price.data
        
        # Handle image upload if provided
        if form.image.data:
            # Delete old image if it exists
            if product.image_path:
                old_image_path = os.path.join('static', product.image_path)
                if os.path.exists(old_image_path):
                    try:
                        os.remove(old_image_path)
                    except:
                        pass  # If deletion fails, continue anyway
            
            # Save new image
            image_file = form.image.data
            filename = secure_filename(f"{uuid.uuid4()}_{image_file.filename}")
            upload_folder = os.path.join('static', 'uploads', 'products')
            
            # Ensure upload directory exists
            os.makedirs(upload_folder, exist_ok=True)
            
            # Save the file
            image_path = os.path.join(upload_folder, filename)
            image_file.save(image_path)
            
            # Store the relative path in the database
            product.image_path = os.path.join('uploads', 'products', filename)
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('products'))
    
    # Don't fill image field with old data
    form.image.data = None
    
    return render_template('products_edit.html', form=form, product=product)

# Order routes
@app.route('/orders')
@login_required
def orders():
    # First, log debug info so we can see what's happening
    app.logger.info(f"Current user ID: {current_user.id}, Role: {current_user.role}")
    
    if current_user.role == Role.CUSTOMER:
        # Customers see their placed orders
        orders = Order.query.filter_by(customer_id=current_user.id).order_by(Order.created_at.desc()).all()
        app.logger.info(f"Customer orders found: {len(orders)}")
        return render_template('customer/orders.html', orders=orders)
    else:
        # Get both orders where user is supplier and orders where user is customer
        supplier_orders = Order.query.filter_by(supplier_id=current_user.id).order_by(Order.created_at.desc()).all()
        customer_orders = Order.query.filter_by(customer_id=current_user.id).order_by(Order.created_at.desc()).all()
        
        # Combine orders
        all_orders = []
        all_orders.extend(supplier_orders)
        all_orders.extend(customer_orders)
        
        # Sort by created_at in descending order
        all_orders.sort(key=lambda order: order.created_at, reverse=True)
        
        app.logger.info(f"Found {len(supplier_orders)} supplier orders and {len(customer_orders)} customer orders")
        
        # Log orders for debugging
        for order in all_orders:
            app.logger.info(f"Order: {order.id}, Number: {order.order_number}, " + 
                          f"Customer: {order.customer_id}, Supplier: {order.supplier_id}, " + 
                          f"Status: {order.status}, Type: {'Incoming' if order.supplier_id == current_user.id else 'Outgoing'}")
        
        if current_user.role == Role.RETAILER:
            return render_template('retailer/orders.html', orders=all_orders)
        elif current_user.role == Role.WHOLESALER:
            return render_template('wholesaler/orders.html', orders=all_orders)
        elif current_user.role == Role.MANUFACTURER:
            return render_template('manufacturer/orders.html', orders=all_orders)
    
    # Fallback - this should never happen but just in case
    return render_template('errors/404.html'), 404

@app.route('/orders/<int:order_id>')
@login_required
def view_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure the user has permission to view this order
    if not (order.customer_id == current_user.id or order.supplier_id == current_user.id):
        flash('You do not have permission to view this order.', 'danger')
        return redirect(url_for('orders'))
    
    # If this is an AJAX request, return just the order details template
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('order_details.html', order=order)
    
    # Otherwise, return the full page with layout
    return render_template('view_order.html', order=order)

@app.route('/place_order', methods=['GET', 'POST'])
@login_required
@requires_role([Role.CUSTOMER, Role.RETAILER, Role.WHOLESALER])
def place_order():
    form = OrderForm()
    
    app.logger.info(f"Processing place_order for user: {current_user.id}, role: {current_user.role}")
    
    # Set available suppliers based on role
    if current_user.role == Role.CUSTOMER:
        suppliers = User.query.filter_by(role=Role.RETAILER).all()
        supplier_type = "retailers"
    elif current_user.role == Role.RETAILER:
        suppliers = User.query.filter_by(role=Role.WHOLESALER).all()
        supplier_type = "wholesalers"
    elif current_user.role == Role.WHOLESALER:
        suppliers = User.query.filter_by(role=Role.MANUFACTURER).all()
        supplier_type = "manufacturers"
    
    app.logger.info(f"Found {len(suppliers)} suppliers of type {supplier_type}")
    
    # Check if we have any suppliers
    if not suppliers:
        flash(f'There are no {supplier_type} available in the system yet. Please try again later.', 'warning')
        return redirect(url_for('dashboard'))
    
    # Set supplier choices for the form
    supplier_choices = [(s.id, s.company_name or s.username) for s in suppliers]
    form.supplier_id.choices = supplier_choices
    
    if form.validate_on_submit():
        # Make sure the supplier still exists
        supplier = User.query.get(form.supplier_id.data)
        if not supplier:
            flash('The selected supplier is no longer available.', 'danger')
            return redirect(url_for('place_order'))
            
        # Check if supplier has any products in inventory
        supplier_has_inventory = Inventory.query.filter_by(user_id=supplier.id).first() is not None
        
        # Create a new order
        order = Order(
            order_number=generate_order_number(),
            customer_id=current_user.id,
            supplier_id=form.supplier_id.data,
            status=OrderStatus.PENDING
        )
        db.session.add(order)
        db.session.commit()
        
        # Notify the supplier
        notify_user(
            user_id=order.supplier_id,
            message=f"New order #{order.order_number} received from {current_user.username}",
            related_order_id=order.id
        )
        
        if not supplier_has_inventory:
            flash('Order placed, but the supplier currently has no inventory. They will need to stock up before your order can be fulfilled.', 'warning')
        else:
            flash('Order placed successfully!', 'success')
            
        return redirect(url_for('add_order_items', order_id=order.id))
    
    return render_template('place_order.html', form=form, suppliers=suppliers)

@app.route('/orders/<int:order_id>/add_items', methods=['GET', 'POST'])
@login_required
def add_order_items(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure the user has permission
    if order.customer_id != current_user.id:
        flash('You do not have permission to modify this order.', 'danger')
        return redirect(url_for('orders'))
    
    form = OrderItemForm()
    
    # Get available products from the supplier
    app.logger.info(f"Getting inventory for supplier id: {order.supplier_id}")
    supplier_inventory = Inventory.query.filter_by(user_id=order.supplier_id).all()
    app.logger.info(f"Found {len(supplier_inventory)} inventory items from supplier")
    
    available_products = [(inv.product_id, f"{inv.product.name} ({inv.product.size}, {inv.product.color or 'No color'})") 
                          for inv in supplier_inventory if inv.quantity > 0]
    
    # Check if we have any available products
    if not available_products:
        app.logger.warning(f"No available products with stock found for supplier {order.supplier_id}")
        # Add placeholder if no products available
        available_products = [(0, "No products available")]
    
    app.logger.info(f"Available products: {available_products}")
    
    # Set form choices
    form.product_id.choices = available_products
    
    if form.validate_on_submit():
        # Make sure a valid product is selected
        if form.product_id.data == 0:
            flash('No products are available from this supplier. Please try another supplier.', 'danger')
            return redirect(url_for('orders'))
            
        # Check if supplier has enough stock
        inventory = Inventory.query.filter_by(
            user_id=order.supplier_id,
            product_id=form.product_id.data
        ).first()
        
        if not inventory or inventory.quantity < form.quantity.data:
            flash('Supplier does not have enough stock for this order.', 'danger')
        else:
            # Add item to order
            order_item = OrderItem(
                order_id=order.id,
                product_id=form.product_id.data,
                quantity=form.quantity.data,
                unit_price=form.unit_price.data
            )
            db.session.add(order_item)
            
            # Update order total
            if form.quantity.data and form.unit_price.data:  # Make sure both values are not None
                order.total_amount += (form.quantity.data * form.unit_price.data)
                db.session.commit()
                
                flash('Item added to order!', 'success')
            else:
                flash('Invalid quantity or price.', 'danger')
    
    order_items = OrderItem.query.filter_by(order_id=order.id).all()
    
    # Get complete inventory data for the template
    supplier_inventory = Inventory.query.filter_by(user_id=order.supplier_id).join(Product).all()
    
    return render_template('add_order_items.html', form=form, order=order, items=order_items, supplier_inventory=supplier_inventory)

@app.route('/orders/<int:order_id>/process', methods=['POST'])
@login_required
def process_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure user has permission
    if order.supplier_id != current_user.id:
        flash('You do not have permission to process this order.', 'danger')
        return redirect(url_for('orders'))
    
    # Check inventory for all items
    can_fulfill = True
    for item in order.items:
        inventory = Inventory.query.filter_by(
            user_id=current_user.id,
            product_id=item.product_id
        ).first()
        
        if not inventory or inventory.quantity < item.quantity:
            can_fulfill = False
            
            # If we're a retailer or wholesaler, we need to order from our supplier
            if current_user.role in [Role.RETAILER, Role.WHOLESALER]:
                # Determine the supplier based on current role
                if current_user.role == Role.RETAILER:
                    suppliers = User.query.filter_by(role=Role.WHOLESALER).all()
                elif current_user.role == Role.WHOLESALER:
                    suppliers = User.query.filter_by(role=Role.MANUFACTURER).all()
                
                if suppliers:
                    # Create an order with our supplier
                    supplier_order = Order(
                        order_number=generate_order_number(),
                        customer_id=current_user.id,
                        supplier_id=suppliers[0].id,  # Choose first supplier for simplicity
                        status=OrderStatus.PENDING
                    )
                    db.session.add(supplier_order)
                    db.session.commit()
                    
                    # Add the items we need
                    supplier_order_item = OrderItem(
                        order_id=supplier_order.id,
                        product_id=item.product_id,
                        quantity=item.quantity,
                        unit_price=item.unit_price * 0.8  # 20% discount for B2B
                    )
                    db.session.add(supplier_order_item)
                    supplier_order.total_amount += (item.quantity * item.unit_price * 0.8)
                    db.session.commit()
                    
                    # Notify supplier
                    notify_user(
                        user_id=supplier_order.supplier_id,
                        message=f"New order #{supplier_order.order_number} received from {current_user.username}",
                        related_order_id=supplier_order.id
                    )
                    
                    flash(f'Order placed with supplier for product {item.product.name}', 'info')
    
    if can_fulfill:
        # Update inventory
        for item in order.items:
            inventory = Inventory.query.filter_by(
                user_id=current_user.id,
                product_id=item.product_id
            ).first()
            
            if inventory:
                inventory.quantity -= item.quantity
                db.session.commit()
        
        # Update order status
        order.status = OrderStatus.PROCESSING
        db.session.commit()
        
        # Notify customer
        notify_user(
            user_id=order.customer_id,
            message=f"Your order #{order.order_number} is now being processed",
            related_order_id=order.id
        )
        
        flash('Order processed successfully! Inventory has been updated.', 'success')
    else:
        flash('Cannot fulfill order due to insufficient inventory. Orders have been placed with suppliers.', 'warning')
    
    return redirect(url_for('orders'))

@app.route('/orders/<int:order_id>/complete', methods=['POST'])
@login_required
def complete_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure user has permission
    if order.supplier_id != current_user.id:
        flash('You do not have permission to complete this order.', 'danger')
        return redirect(url_for('orders'))
    
    # Update order status
    order.status = OrderStatus.SHIPPED
    db.session.commit()
    
    # Notify customer
    notify_user(
        user_id=order.customer_id,
        message=f"Your order #{order.order_number} has been shipped",
        related_order_id=order.id
    )
    
    flash('Order marked as shipped!', 'success')
    return redirect(url_for('orders'))

@app.route('/orders/<int:order_id>/receive', methods=['POST'])
@login_required
def receive_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Ensure user has permission
    if order.customer_id != current_user.id:
        flash('You do not have permission to mark this order as received.', 'danger')
        return redirect(url_for('orders'))
    
    # Update order status
    order.status = OrderStatus.DELIVERED
    db.session.commit()
    
    # If user is a retailer or wholesaler, update their inventory
    if current_user.role in [Role.RETAILER, Role.WHOLESALER, Role.MANUFACTURER]:
        for item in order.items:
            inventory = Inventory.query.filter_by(
                user_id=current_user.id,
                product_id=item.product_id
            ).first()
            
            if inventory:
                inventory.quantity += item.quantity
                db.session.commit()
            else:
                # Create new inventory entry
                new_inventory = Inventory(
                    user_id=current_user.id,
                    product_id=item.product_id,
                    quantity=item.quantity,
                    min_stock_level=10
                )
                db.session.add(new_inventory)
                db.session.commit()
    
    flash('Order marked as received!', 'success')
    return redirect(url_for('orders'))

# Notification routes
@app.route('/notifications')
@login_required
def notifications():
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).all()
    
    return render_template('notifications.html', notifications=notifications)

@app.route('/notifications/mark_read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    notification = Notification.query.get_or_404(notification_id)
    
    # Ensure user has permission
    if notification.user_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    notification.is_read = True
    db.session.commit()
    
    return jsonify({'success': True})

# API routes for AJAX requests
@app.route('/api/check_inventory/<int:product_id>/<int:quantity>')
@login_required
def api_check_inventory(product_id, quantity):
    inventory = Inventory.query.filter_by(
        user_id=current_user.id,
        product_id=product_id
    ).first()
    
    if not inventory:
        return jsonify({'available': False, 'message': 'Product not in inventory'})
    
    available = inventory.quantity >= quantity
    return jsonify({
        'available': available,
        'current_stock': inventory.quantity,
        'message': 'Stock available' if available else 'Insufficient stock'
    })

@app.route('/api/notifications/count')
@login_required
def api_notification_count():
    count = Notification.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).count()
    
    return jsonify({'count': count})

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('errors/500.html'), 500
