from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField, TextAreaField, HiddenField, FloatField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange
from models import User, Role, ProductCategory, ProductGender

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[
        (Role.CUSTOMER, 'Customer'),
        (Role.RETAILER, 'Retailer'),
        (Role.WHOLESALER, 'Wholesaler'),
        (Role.MANUFACTURER, 'Manufacturer')
    ], validators=[DataRequired()])
    company_name = StringField('Company Name')
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')

class ProductForm(FlaskForm):
    name = StringField('Product Name', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description')
    sku = StringField('SKU', validators=[DataRequired(), Length(max=50)])
    category = SelectField('Category', choices=[
        (ProductCategory.TSHIRT, 'T-Shirt'),
        (ProductCategory.SHOES, 'Shoes'),
        (ProductCategory.ACCESSORIES, 'Accessories'),
        (ProductCategory.DRESS, 'Dress')
    ], validators=[DataRequired()])
    size = SelectField('Size', choices=[
        ('XS', 'Extra Small'),
        ('S', 'Small'),
        ('M', 'Medium'),
        ('L', 'Large'),
        ('XL', 'Extra Large'),
        ('XXL', 'Double XL'),
        ('5', 'Size 5'),
        ('6', 'Size 6'),
        ('7', 'Size 7'),
        ('8', 'Size 8'),
        ('9', 'Size 9'),
        ('10', 'Size 10'),
        ('11', 'Size 11'),
        ('12', 'Size 12'),
        ('OS', 'One Size')
    ])
    color = StringField('Color', validators=[Length(max=30)])
    pattern = StringField('Pattern', validators=[Length(max=50)])
    gender = SelectField('Gender', choices=[
        (ProductGender.MENS, 'Men\'s'),
        (ProductGender.WOMENS, 'Women\'s'),
        (ProductGender.UNISEX, 'Unisex')
    ], validators=[DataRequired()])
    price = FloatField('Price ($)', validators=[DataRequired(), NumberRange(min=0.01)])
    image = FileField('Product Image', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    submit = SubmitField('Save Product')
    
    def validate_sku(self, sku):
        from app import db
        from models import Product
        
        # Get the product ID if we're in edit mode
        product_id = None
        if hasattr(self, 'product_id') and self.product_id:
            product_id = self.product_id
            
        # Check if the SKU exists for another product
        existing = Product.query.filter(Product.sku == sku.data).first()
        if existing and (not product_id or existing.id != product_id):
            raise ValidationError('This SKU is already in use. Please choose a unique SKU.')

class InventoryUpdateForm(FlaskForm):
    product_id = HiddenField('Product ID', validators=[DataRequired()])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=0)])
    min_stock_level = IntegerField('Minimum Stock Level', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Update Inventory')

class OrderForm(FlaskForm):
    supplier_id = SelectField('Supplier ID', coerce=int, validators=[DataRequired()])
    customer_notes = TextAreaField('Notes')
    submit = SubmitField('Place Order')

class OrderItemForm(FlaskForm):
    product_id = SelectField('Product', coerce=int, validators=[DataRequired()])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])
    unit_price = FloatField('Unit Price', validators=[NumberRange(min=0.01)])
    submit = SubmitField('Add to Order')
