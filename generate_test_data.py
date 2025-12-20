#!/usr/bin/env python3
"""
Script to generate test CSV files with random product data.
"""
import csv
import random
import os

def generate_product_data(num_rows):
    """Generate random product data."""
    products = []

    # Product categories for realistic names
    categories = [
        "Electronics", "Clothing", "Books", "Home & Garden",
        "Sports", "Beauty", "Toys", "Automotive", "Health", "Food"
    ]

    adjectives = ["Premium", "Deluxe", "Professional", "Essential", "Classic", "Modern", "Advanced", "Compact"]
    product_types = {
        "Electronics": ["Laptop", "Phone", "Tablet", "Headphones", "Camera", "Speaker", "Monitor", "Keyboard"],
        "Clothing": ["Shirt", "Pants", "Dress", "Jacket", "Shoes", "Hat", "Socks", "Gloves"],
        "Books": ["Novel", "Textbook", "Guide", "Manual", "Biography", "Cookbook", "Dictionary"],
        "Home & Garden": ["Chair", "Table", "Lamp", "Plant", "Tool", "Appliance", "Decoration"],
        "Sports": ["Ball", "Racket", "Shoes", "Jersey", "Equipment", "Gear", "Accessory"],
        "Beauty": ["Cream", "Shampoo", "Makeup", "Perfume", "Brush", "Mirror", "Treatment"],
        "Toys": ["Doll", "Car", "Puzzle", "Game", "Figure", "Building Set", "Educational Toy"],
        "Automotive": ["Part", "Accessory", "Tool", "Cleaner", "Cover", "Light", "Sensor"],
        "Health": ["Supplement", "Equipment", "Monitor", "Bandage", "Cream", "Device"],
        "Food": ["Snack", "Beverage", "Ingredient", "Mix", "Sauce", "Seasoning"]
    }

    description_templates = [
        "High-quality product perfect for everyday use.",
        "Premium product with advanced features.",
        "Professional-grade product designed for optimal performance.",
        "Essential product that meets all your daily needs.",
        "Modern product featuring the latest technology and design."
    ]

    for i in range(num_rows):
        # Generate SKU
        sku = f"PROD-{str(i+1).zfill(6)}"

        # Generate product name
        category = random.choice(categories)
        product_type = random.choice(product_types[category])
        adjective = random.choice(adjectives)
        name = f"{adjective} {product_type}"

        # Generate description
        description = random.choice(description_templates)

        # Generate price (between $1 and $9999)
        price = round(random.uniform(1, 9999), 2)

        # Generate active status (70% chance of being active)
        active = random.random() < 0.7

        products.append({
            'sku': sku,
            'name': name,
            'description': description,
            'price': price,
            'active': active
        })

    return products

def write_csv_file(filename, data):
    """Write data to CSV file."""
    fieldnames = ['sku', 'name', 'description', 'price', 'active']

    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"Generated {filename} with {len(data)} rows")

def main():
    """Generate test CSV files."""
    print("Generating 10k test CSV file...")
    print("=" * 50)

    # Generate 10k entries
    filename = "test_10k.csv"
    print(f"\nGenerating {filename}...")

    # Generate data
    data = generate_product_data(10000)

    # Write to file
    write_csv_file(filename, data)

    # Show sample
    print("Sample data:")
    for i, row in enumerate(data[:3]):
        print(f"  {i+1}. SKU: {row['sku']}, Name: {row['name']}, Price: ${row['price']}")

    print(f"  ... and {len(data) - 3} more rows")

    print("\n" + "=" * 50)
    print("CSV file generated successfully!")
    print("\nFile created:")
    file_size = os.path.getsize(filename)
    print(f"  - {filename}: {len(data):,} rows ({file_size:,} bytes)")

if __name__ == "__main__":
    main()
