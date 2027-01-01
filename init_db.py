import sqlite3

connection = sqlite3.connect("servicewise.db")
cursor = connection.cursor()

cursor.execute("PRAGMA foreign_keys = ON")

# Create services table
cursor.execute("""
CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    estimated_price REAL NOT NULL
)
""")

# Create providers table
cursor.execute("""
CREATE TABLE IF NOT EXISTS providers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER NOT NULL,
    provider_name TEXT NOT NULL,
    price REAL NOT NULL,
    rating REAL,
    location TEXT,
    FOREIGN KEY (service_id) REFERENCES services(id),
    UNIQUE(service_id, provider_name)
)
""")

# Service name, description and base price
services = [
    ("Plumbing", "Tap, pipe and leakage repairs", 400),
    ("Electrical", "Basic electrical repairs", 650),
    ("Cleaning", "Home cleaning services", 900),
    ("Painting", "Room and home painting", 1500),
    ("AC Repair", "AC servicing and repair", 800),
    ("Carpentry", "Furniture and wood repairs", 700),
    ("Washing Machine Repair", "Washing machine repair", 600),
    ("Refrigerator Repair", "Fridge servicing and repair", 750),
    ("Pest Control", "Home pest control treatment", 1200),
    ("Gardening", "Garden maintenance", 500),
    ("Appliance Installation", "Home appliance installation", 550),
    ("Home Sanitization", "Home sanitization service", 1000)
]

# Fictional provider names
provider_names = [
    "QuickFix",
    "HomeCare",
    "SmartServe"
]

locations = [
    "Balaji Nagar, Pune",
    "Katraj, Pune",
    "Swargate, Pune"
]

for name, description, base_price in services:

    cursor.execute("""
        INSERT INTO services
        (name, description, estimated_price)
        SELECT ?, ?, ?
        WHERE NOT EXISTS (
            SELECT 1 FROM services WHERE name = ?
        )
    """, (name, description, base_price, name))

    cursor.execute("""
        SELECT id FROM services WHERE name = ?
    """, (name,))

    service_id = cursor.fetchone()[0]

    prices = [
        base_price,
        base_price + 150,
        base_price + 250
    ]

    ratings = [4.5, 4.7, 4.3]

    for i in range(3):

        provider_name = provider_names[i] + " " + name

        cursor.execute("""
            INSERT OR IGNORE INTO providers
            (service_id, provider_name, price, rating, location)
            VALUES (?, ?, ?, ?, ?)
        """, (
            service_id,
            provider_name,
            prices[i],
            ratings[i],
            locations[i]
        ))

connection.commit()

cursor.execute("SELECT COUNT(*) FROM services")
service_count = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM providers")
provider_count = cursor.fetchone()[0]

connection.close()

print("ServiceWise database updated successfully!")
print("Total Services:", service_count)
print("Total Providers:", provider_count)