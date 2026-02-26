import os
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor, Json
from dotenv import load_dotenv
from datetime import datetime
from contextlib import contextmanager
from models.category import Category
from models.product import Product
from models.car_model import CarModel
from models.activity_log import ActivityLog

load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.conn_str = os.getenv('DATABASE_URL')
        if not self.conn_str:
            raise ValueError("DATABASE_URL environment variable is not set")
        
        # Initialize connection pool
        # Min 1 connection, Max 10 connections
        try:
            self.pool = pool.SimpleConnectionPool(
                1, 10,
                self.conn_str,
                cursor_factory=RealDictCursor
            )
            print(f"Database pool initialized successfully for host: {self.conn_str.split('@')[1].split('/')[0] if '@' in self.conn_str else 'unknown'}")
        except Exception as e:
            print(f"Failed to initialize database pool: {e}")
            raise

        self.init_db()

    @contextmanager
    def get_connection(self):
        conn = self.pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.putconn(conn)

    def init_db(self):
        """Initialize database tables and seed if empty."""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Create Categories Table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS categories (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        description TEXT,
                        image VARCHAR(255)
                    )
                """)

                # Create Car Models Table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS car_models (
                        id SERIAL PRIMARY KEY,
                        make VARCHAR(255) NOT NULL,
                        model VARCHAR(255) NOT NULL,
                        year_start INTEGER NOT NULL,
                        year_end INTEGER,
                        engine_types JSONB,
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Create Products Table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS products (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        price DECIMAL(10, 2) NOT NULL,
                        description TEXT,
                        category VARCHAR(255),
                        image VARCHAR(255),
                        in_stock BOOLEAN DEFAULT TRUE,
                        quantity INTEGER DEFAULT 0,
                        brand VARCHAR(255),
                        vehicle_compatibility JSONB,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # Create Activity Logs Table
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS activity_logs (
                        id SERIAL PRIMARY KEY,
                        user_email VARCHAR(255),
                        activity_type VARCHAR(50) NOT NULL,
                        description TEXT,
                        entity_type VARCHAR(50),
                        entity_id INTEGER,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        ip_address VARCHAR(45),
                        user_role VARCHAR(50)
                    )
                """)
                conn.commit()

                # Seed data if empty
                cur.execute("SELECT count(*) FROM categories")
                if cur.fetchone()['count'] == 0:
                    self.seed_categories(cur)
                
                cur.execute("SELECT count(*) FROM car_models")
                if cur.fetchone()['count'] == 0:
                    self.seed_car_models(cur)
                    
                cur.execute("SELECT count(*) FROM products")
                if cur.fetchone()['count'] == 0:
                    self.seed_products(cur)
                
                conn.commit()

    def seed_categories(self, cur):
        categories = [
            (1, "Brakes", "All brake-related parts including pads, discs, and calipers", "brake_pads.jpg"),
            (2, "Fluids", "Engine oils, transmission fluids, brake fluids, and coolants", "engine_oil.jpg"),
            (3, "Filters", "Air filters, oil filters, fuel filters, and cabin filters", "air_filter.jpg"),
            (4, "Engine Parts", "Engine components, gaskets, belts, and spark plugs", "engine_parts.jpg"),
            (5, "Suspension", "Shock absorbers, struts, springs, and suspension components", "suspension.jpg"),
            (6, "Electrical", "Batteries, alternators, starters, and electrical components", "battery.jpg"),
            (11, "Exterior", "Body parts, mirrors, trim, and exterior accessories", "exterior.jpg"),
            (12, "Fuel System", "Fuel pumps, injectors, fuel lines, and fuel system components", "fuel_system.jpg")
        ]
        # Using manual IDs to preserve relationships if needed, but SERIAL usually handles it.
        # However, products reference category names, not IDs.
        for cat in categories:
            cur.execute(
                "INSERT INTO categories (id, name, description, image) VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
                cat
            )
        # Reset sequence
        cur.execute("SELECT setval('categories_id_seq', (SELECT MAX(id) FROM categories))")

    def seed_car_models(self, cur):
        models = [
            (1, "Toyota", "Camry", 2018, 2023, Json(["2.5L I4", "3.5L V6"]), "Popular sedan"),
            (2, "Honda", "Civic", 2016, None, Json(["1.5L Turbo", "2.0L I4"]), "Compact car"),
            (3, "Ford", "F-150", 2015, None, Json(["3.5L V6", "5.0L V8", "3.5L EcoBoost"]), "Full-size pickup"),
            (4, "Nissan", "Altima", 2019, None, Json(["2.5L I4"]), "Midsize sedan")
        ]
        for model in models:
            cur.execute(
                "INSERT INTO car_models (id, make, model, year_start, year_end, engine_types, notes) VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
                model
            )
        cur.execute("SELECT setval('car_models_id_seq', (SELECT MAX(id) FROM car_models))")

    def seed_products(self, cur):
        products = [
            (1, "Brake Pads - Standard", 150.00, "High-quality brake pads for optimal stopping power.", "Brakes", "brake_pads.jpg", True, 45, "Bosch", Json([1, 2])),
            (2, "Engine Oil 5L - Synthetic", 220.00, "Premium synthetic engine oil for all vehicle types.", "Fluids", "engine_oil.jpg", True, 28, "Castrol", Json([1, 3])),
            (3, "Air Filter - Performance", 80.00, "Performance air filter for better engine breathing.", "Filters", "air_filter.jpg", True, 12, "Mahle", Json([2, 3])),
            (4, "Spark Plugs (Set of 4)", 120.00, "Iridium spark plugs for improved ignition.", "Engine Parts", "spark_plugs.jpg", True, 20, "NGK", Json([1, 4])),
            (5, "Headlight Bulbs (Pair)", 95.00, "Bright and long-lasting headlight bulbs.", "Lighting", "headlight.jpg", False, 0, "Hella", Json([1, 2])),
            (6, "Transmission Fluid (4L)", 180.00, "High-quality transmission fluid for smooth shifts.", "Fluids", "transmission-fluid.png", True, 18, "Mobil", Json([2])),
            (7, "Brake Pads - Performance", 190.00, "Performance brake pads for spirited driving.", "Brakes", "brake_pads.jpg", True, 16, "Brembo", Json([1, 3])),
            (8, "Engine Oil 5L - High Mileage", 210.00, "Synthetic blend for high-mileage engines.", "Fluids", "engine_oil.jpg", True, 22, "Shell", Json([2])),
            (9, "Cabin Air Filter", 35.00, "Premium cabin filter for clean interior air.", "Filters", "air_filter.jpg", True, 30, "Valeo", Json([1, 2, 3])),
            (10, "Spark Plugs (Set of 6)", 180.00, "Premium spark plugs for V6 engines.", "Engine Parts", "spark_plugs.jpg", True, 10, "Denso", Json([3])),
            (11, "Wiper Blades (Pair)", 45.00, "All-weather wiper blades for clear visibility.", "Electrical", "headlight.jpg", True, 18, "Bosch", Json([1, 2, 3])),
            (12, "Power Steering Fluid (1L)", 40.00, "Quality fluid for smooth steering.", "Fluids", "transmission-fluid.png", True, 25, "Valvoline", Json([4])),
            (13, "Brake Pads - Heavy Duty", 210.00, "Heavy-duty pads for trucks and SUVs.", "Brakes", "brake_pads.jpg", True, 9, "Bosch", Json([3])),
            (14, "Engine Oil 1L - Synthetic", 55.00, "Top-up synthetic engine oil.", "Fluids", "engine_oil.jpg", True, 50, "Castrol", Json([1, 2])),
            (15, "Air Filter - Economy", 60.00, "Economy air filter with solid performance.", "Filters", "air_filter.jpg", True, 40, "Mahle", Json([4])),
            (16, "Spark Plugs (Copper)", 90.00, "Copper spark plugs for older engines.", "Engine Parts", "spark_plugs.jpg", True, 25, "NGK", Json([2])),
            (17, "Headlight Halogen Bulbs", 75.00, "Standard halogen headlight bulbs.", "Electrical", "headlight.jpg", True, 35, "Hella", Json([1, 2, 3])),
            (18, "Transmission Fluid - ATF", 165.00, "Automatic transmission fluid.", "Fluids", "transmission-fluid.png", True, 15, "Mobil", Json([1, 4])),
            (19, "Brake Pads - Ceramic", 200.00, "Low-dust ceramic brake pads.", "Brakes", "brake_pads.jpg", True, 13, "Brembo", Json([2])),
            (20, "Engine Oil 5L - Economy", 180.00, "Economy synthetic blend.", "Fluids", "engine_oil.jpg", True, 32, "Shell", Json([3, 4])),
            (21, "Cabin Air Filter - Carbon", 48.00, "Activated carbon cabin filter.", "Filters", "air_filter.jpg", True, 27, "Valeo", Json([2])),
            (22, "Spark Plugs (Platinum)", 150.00, "Long-life platinum spark plugs.", "Engine Parts", "spark_plugs.jpg", True, 11, "Denso", Json([2, 3])),
            (23, "Wiper Blades - Premium", 65.00, "Premium wiper blades set.", "Electrical", "headlight.jpg", True, 20, "Bosch", Json([3, 4])),
            (24, "Power Steering Fluid - Synthetic", 60.00, "Synthetic power steering fluid.", "Fluids", "transmission-fluid.png", True, 18, "Valvoline", Json([1, 2]))
        ]
        
        for p in products:
             cur.execute(
                """
                INSERT INTO products 
                (id, name, price, description, category, image, in_stock, quantity, brand, vehicle_compatibility) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
                """,
                p
            )
        cur.execute("SELECT setval('products_id_seq', (SELECT MAX(id) FROM products))")

    # --- Categories ---
    def get_all_categories(self):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM categories ORDER BY id")
                rows = cur.fetchall()
                # Return dictionary for compatibility with some views if needed, 
                # or list of objects.
                # app.py expects objects that have .name, .id attributes.
                return {row['id']: Category.from_dict(row) for row in rows}
    
    def get_category_names(self):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT name FROM categories ORDER BY name")
                return [row['name'] for row in cur.fetchall()]

    def add_category(self, name, description=None, image=None):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO categories (name, description, image) VALUES (%s, %s, %s) RETURNING id",
                    (name, description, image)
                )
                new_id = cur.fetchone()['id']
                conn.commit()
                return Category(new_id, name, description, image)

    def update_category(self, category_id, name, description=None, image=None):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                fields = []
                params = []
                if name:
                    fields.append("name = %s")
                    params.append(name)
                if description is not None:
                    fields.append("description = %s")
                    params.append(description)
                if image:
                    fields.append("image = %s")
                    params.append(image)
                
                if not fields:
                    return None
                
                params.append(category_id)
                cur.execute(
                    f"UPDATE categories SET {', '.join(fields)} WHERE id = %s RETURNING *",
                    params
                )
                row = cur.fetchone()
                conn.commit()
                if row:
                    return Category.from_dict(row)
                return None

    def delete_category(self, category_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                # Get category name first to update products
                cur.execute("SELECT name FROM categories WHERE id = %s", (category_id,))
                cat = cur.fetchone()
                if not cat:
                    return False
                
                cat_name = cat['name']
                
                # Update products
                cur.execute(
                    "UPDATE products SET category = 'Uncategorized' WHERE category = %s",
                    (cat_name,)
                )
                
                # Delete category
                cur.execute("DELETE FROM categories WHERE id = %s", (category_id,))
                conn.commit()
                return True

    def get_category(self, category_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM categories WHERE id = %s", (category_id,))
                row = cur.fetchone()
                if row:
                    return Category.from_dict(row)
                return None

    # --- Products ---
    def get_all_products(self):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products ORDER BY id")
                rows = cur.fetchall()
                return {row['id']: Product.from_dict(row) for row in rows}

    def get_product(self, product_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
                row = cur.fetchone()
                if row:
                    return Product.from_dict(row)
                return None

    def get_products_by_category(self, category_name):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM products WHERE category = %s ORDER BY id", (category_name,))
                rows = cur.fetchall()
                return [Product.from_dict(row) for row in rows]

    def add_product(self, name, price, description, category, image, quantity=0, brand=None, vehicle_compatibility=None):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO products 
                    (name, price, description, category, image, in_stock, quantity, brand, vehicle_compatibility) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING *
                    """,
                    (name, price, description, category, image, quantity > 0, quantity, brand, Json(vehicle_compatibility or []))
                )
                row = cur.fetchone()
                conn.commit()
                return Product.from_dict(row)

    def update_product(self, product_id, **kwargs):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                fields = []
                params = []
                
                for key, value in kwargs.items():
                    if key in ['name', 'price', 'description', 'category', 'image', 'brand', 'quantity']:
                        fields.append(f"{key} = %s")
                        params.append(value)
                    elif key == 'vehicle_compatibility':
                        fields.append("vehicle_compatibility = %s")
                        params.append(Json(value))
                
                if 'quantity' in kwargs:
                    fields.append("in_stock = %s")
                    params.append(kwargs['quantity'] > 0)
                    fields.append("updated_at = CURRENT_TIMESTAMP")
                
                if not fields:
                    return None
                    
                params.append(product_id)
                cur.execute(
                    f"UPDATE products SET {', '.join(fields)} WHERE id = %s RETURNING *",
                    params
                )
                row = cur.fetchone()
                conn.commit()
                if row:
                    return Product.from_dict(row)
                return None

    def delete_product(self, product_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
                conn.commit()
                return cur.rowcount > 0

    def search_products(self, query):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM products WHERE name ILIKE %s OR description ILIKE %s OR category ILIKE %s",
                    (f"%{query}%", f"%{query}%", f"%{query}%")
                )
                rows = cur.fetchall()
                return [Product.from_dict(row) for row in rows]

    # --- Car Models ---
    def get_all_car_models(self):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM car_models ORDER BY make, model")
                rows = cur.fetchall()
                return {row['id']: CarModel.from_dict(row) for row in rows}

    def get_car_model(self, model_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM car_models WHERE id = %s", (model_id,))
                row = cur.fetchone()
                if row:
                    return CarModel.from_dict(row)
                return None

    def add_car_model(self, make, model, year_start, year_end=None, engine_types=None, notes=None):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO car_models 
                    (make, model, year_start, year_end, engine_types, notes) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING *
                    """,
                    (make, model, year_start, year_end, Json(engine_types or []), notes)
                )
                row = cur.fetchone()
                conn.commit()
                return CarModel.from_dict(row)

    def update_car_model(self, model_id, **kwargs):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                fields = []
                params = []
                
                for key, value in kwargs.items():
                    if key in ['make', 'model', 'year_start', 'year_end', 'notes']:
                        fields.append(f"{key} = %s")
                        params.append(value)
                    elif key == 'engine_types':
                        fields.append("engine_types = %s")
                        params.append(Json(value))
                
                if not fields:
                    return None
                
                fields.append("updated_at = CURRENT_TIMESTAMP")
                params.append(model_id)
                
                cur.execute(
                    f"UPDATE car_models SET {', '.join(fields)} WHERE id = %s RETURNING *",
                    params
                )
                row = cur.fetchone()
                conn.commit()
                if row:
                    return CarModel.from_dict(row)
                return None

    def delete_car_model(self, model_id):
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM car_models WHERE id = %s", (model_id,))
                conn.commit()
                return cur.rowcount > 0

    # --- Activity Logging ---
    def log_activity(self, user_email, activity_type, description, entity_type=None, entity_id=None, ip_address=None, user_role=None):
        """
        Log a user or admin activity to the database.
        
        Args:
            user_email (str): Email of the user performing the action
            activity_type (str): Type of activity (CREATE, UPDATE, DELETE, LOGIN, PURCHASE, etc.)
            description (str): Description of what was done
            entity_type (str): Type of entity affected (PRODUCT, CATEGORY, ORDER, USER, etc.)
            entity_id (int): ID of the affected entity
            ip_address (str): IP address of the user
            user_role (str): Role of the user (ADMIN, USER, GUEST, etc.)
        """
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO activity_logs 
                    (user_email, activity_type, description, entity_type, entity_id, timestamp, ip_address, user_role) 
                    VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP, %s, %s)
                    RETURNING *
                    """,
                    (user_email, activity_type, description, entity_type, entity_id, ip_address, user_role)
                )
                row = cur.fetchone()
                conn.commit()
                if row:
                    return ActivityLog.from_dict(row)
                return None

    def get_activity_logs(self, limit=100, offset=0, user_email=None, activity_type=None):
        """
        Get activity logs with optional filtering.
        
        Args:
            limit (int): Maximum number of records to return
            offset (int): Number of records to skip
            user_email (str): Filter by user email
            activity_type (str): Filter by activity type
            
        Returns:
            List of ActivityLog objects
        """
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                query = "SELECT * FROM activity_logs WHERE 1=1"
                params = []
                
                if user_email:
                    query += " AND user_email = %s"
                    params.append(user_email)
                
                if activity_type:
                    query += " AND activity_type = %s"
                    params.append(activity_type)
                
                query += " ORDER BY timestamp DESC LIMIT %s OFFSET %s"
                params.extend([limit, offset])
                
                cur.execute(query, params)
                rows = cur.fetchall()
                return [ActivityLog.from_dict(row) for row in rows]

    def get_activity_logs_count(self, user_email=None, activity_type=None):
        """
        Get the total count of activity logs.
        
        Args:
            user_email (str): Filter by user email
            activity_type (str): Filter by activity type
            
        Returns:
            Total count of matching logs
        """
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                query = "SELECT COUNT(*) as count FROM activity_logs WHERE 1=1"
                params = []
                
                if user_email:
                    query += " AND user_email = %s"
                    params.append(user_email)
                
                if activity_type:
                    query += " AND activity_type = %s"
                    params.append(activity_type)
                
                cur.execute(query, params)
                row = cur.fetchone()
                return row['count'] if row else 0

    def get_recent_activity_logs(self, limit=50):
        """
        Get the most recent activity logs.
        
        Args:
            limit (int): Maximum number of records to return
            
        Returns:
            List of recent ActivityLog objects
        """
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT %s",
                    (limit,)
                )
                rows = cur.fetchall()
                return [ActivityLog.from_dict(row) for row in rows]

    # Properties for backward compatibility
    @property
    def categories(self):
        return self.get_all_categories()

    @property
    def products(self):
        return self.get_all_products()

    @property
    def car_models(self):
        return self.get_all_car_models()
