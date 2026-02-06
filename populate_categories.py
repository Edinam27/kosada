#!/usr/bin/env python3
"""
Script to populate the database with the specified categories.
"""

from database import DatabaseManager

def populate_categories():
    """Populate the database with the specified categories."""
    
    # Initialize database manager
    db = DatabaseManager()
    
    # List of categories to add
    categories_to_add = [
        {"name": "Brakes", "description": "Brake pads, discs, calipers, and brake system components", "image": "brake_pads.jpg"},
        {"name": "Fluids", "description": "Engine oils, transmission fluids, brake fluids, and coolants", "image": "engine_oil.jpg"},
        {"name": "Filters", "description": "Air filters, oil filters, fuel filters, and cabin filters", "image": "air_filter.jpg"},
        {"name": "Ignition", "description": "Spark plugs, ignition coils, and ignition system components", "image": "spark_plugs.jpg"},
        {"name": "Lighting", "description": "Headlights, taillights, bulbs, and lighting accessories", "image": "headlight.jpg"},
        {"name": "Suspension", "description": "Shock absorbers, struts, springs, and suspension components", "image": "suspension.jpg"},
        {"name": "Electrical", "description": "Batteries, alternators, starters, and electrical components", "image": "battery.jpg"},
        {"name": "Cooling", "description": "Radiators, water pumps, thermostats, and cooling system parts", "image": "radiator.jpg"},
        {"name": "Engine", "description": "Engine components, gaskets, belts, and engine accessories", "image": "engine_parts.jpg"},
        {"name": "Sensors", "description": "Temperature sensors, pressure sensors, and diagnostic components", "image": "sensors.jpg"},
        {"name": "Exterior", "description": "Body parts, mirrors, trim, and exterior accessories", "image": "exterior.jpg"},
        {"name": "Fuel System", "description": "Fuel pumps, injectors, fuel lines, and fuel system components", "image": "fuel_system.jpg"}
    ]
    
    # Clear existing categories (optional - comment out if you want to keep existing ones)
    print("Clearing existing categories...")
    db.categories.clear()
    
    # Add new categories
    print("Adding new categories...")
    for i, cat_data in enumerate(categories_to_add, 1):
        category = db.add_category(
            name=cat_data["name"],
            description=cat_data["description"],
            image=cat_data["image"]
        )
        print(f"Added category: {category.name} (ID: {category.id})")
    
    print(f"\nSuccessfully added {len(categories_to_add)} categories to the database!")
    print("\nCurrent categories in database:")
    for cat_id, category in db.categories.items():
        print(f"  {cat_id}: {category.name} - {category.description}")

if __name__ == "__main__":
    populate_categories()