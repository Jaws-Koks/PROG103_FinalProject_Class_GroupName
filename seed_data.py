"""
seed_data.py
------------
Populates the database with:
  1. A default admin user account (for first login).
  2. At least 20 realistic sample household/collection records
     from real Freetown, Sierra Leone neighbourhoods.

Run this once after setting up the project:
    python seed_data.py
"""

import random
from datetime import datetime, timedelta

import database


# Real Freetown/Sierra Leone zone names
ZONES = [
    "Kroo Bay", "Wellington", "Calaba Town", "Kissy",
    "Lumley", "Goderich", "Congo Town", "Aberdeen",
    "Wilberforce", "Tengbeh Town", "Brookfields", "Murray Town"
]

# Common Sierra Leonean first and last names
FIRST_NAMES_MALE = ["Mohamed", "Ibrahim", "Abubakarr", "Alusine", "Foday",
                     "Sahr", "Sorie", "Amara", "Joseph", "Augustine"]
FIRST_NAMES_FEMALE = ["Fatmata", "Mariama", "Aminata", "Isatu", "Adama",
                       "Kadiatu", "Mabinty", "Hawa", "Memunatu", "Yeabu"]
LAST_NAMES = ["Kamara", "Sesay", "Koroma", "Bangura", "Conteh", "Turay",
              "Mansaray", "Kargbo", "Jalloh", "Sankoh", "Kanu", "Fofanah"]

WASTE_TYPES = ["Organic", "Plastic", "Metal", "Mixed", "Paper"]
STATUSES = ["Active", "Inactive", "Pending"]


def random_date_within_last_year():
    """Generates a random date within the past 365 days, as a string."""
    days_ago = random.randint(0, 365)
    date_value = datetime.now() - timedelta(days=days_ago)
    return date_value.strftime("%Y-%m-%d")


def generate_sample_records(count=25):
    """
    Builds a list of `count` realistic sample household records as
    tuples ready for database.insert_record().
    """
    records = []
    for _ in range(count):
        is_male = random.choice([True, False])
        gender = "Male" if is_male else "Female"
        first_name = random.choice(FIRST_NAMES_MALE if is_male else FIRST_NAMES_FEMALE)
        last_name = random.choice(LAST_NAMES)
        full_name = f"{first_name} {last_name}"

        zone = random.choice(ZONES)
        contact = f"076{random.randint(100000, 999999)}"
        waste_type = random.choice(WASTE_TYPES)
        weight_kg = round(random.uniform(2.0, 45.0), 1)
        status = random.choice(STATUSES)
        created_date = random_date_within_last_year()
        last_collection_date = random_date_within_last_year()

        record = (
            full_name, gender, zone, contact, waste_type,
            weight_kg, status, created_date, last_collection_date
        )
        records.append(record)
    return records


def seed_admin_user():
    """Creates a default admin account if one does not already exist."""
    created = database.create_user(
        username="admin",
        password="admin123",
        security_answer="freetown"
    )
    if created:
        print("Default admin user created -> username: admin | password: admin123")
    else:
        print("Admin user already exists, skipping.")


def seed_records(minimum_count=25):
    """Inserts sample records only if the table is currently empty."""
    existing_total = database.count_records()
    if existing_total >= minimum_count:
        print(f"Database already has {existing_total} records, skipping seed.")
        return

    sample_records = generate_sample_records(minimum_count)
    for record in sample_records:
        database.insert_record(record)
    print(f"Inserted {minimum_count} sample records.")


if __name__ == "__main__":
    database.initialize_database()
    seed_admin_user()
    seed_records(25)
    print("Seeding complete. Total records:", database.count_records())
