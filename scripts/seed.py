import random

from faker import Faker

from app.database import Base, SessionLocal, engine
from app import models

fake = Faker("en_IN")  # India-localized names/places where available

REGIONS = ["Rajasthan", "Assam", "Kerala", "Odisha", "Bihar", "Gujarat"]

INCIDENT_TEMPLATES = [
    "Flash flood reported near {place}, water levels rising, {n} families affected.",
    "Building collapse in {place} after heavy rainfall, rescue teams needed urgently.",
    "Road blockage near {place} due to landslide, relief convoy cannot pass.",
    "Power outage across {place} affecting {n} households, backup generators requested.",
    "Fire outbreak reported in {place} market area, spreading to nearby structures.",
    "Drinking water contamination suspected in {place}, {n} residents showing symptoms.",
    "Bridge damage near {place} following storm, structural assessment pending.",
    "Shelter overcrowding reported at {place} relief camp, additional supplies needed.",
]

ITEMS = [("Water", "liters"), ("Rice", "kg"), ("Blankets", "units"),
          ("Medical Kits", "units"), ("Tents", "units"), ("Dry Rations", "kg")]


def seed_depots(db, count=8):
    depots = []
    for _ in range(count):
        depot = models.Depot(
            name=f"{fake.city()} Relief Depot",
            region=random.choice(REGIONS),
            latitude=float(fake.latitude()),
            longitude=float(fake.longitude()),
            capacity=random.randint(200, 2000),
        )
        db.add(depot)
        depots.append(depot)
    db.commit()
    for depot in depots:
        db.refresh(depot)
    return depots


def seed_stock(db, depots):
    for depot in depots:
        for item_name, unit in random.sample(ITEMS, k=random.randint(3, len(ITEMS))):
            db.add(models.StockItem(
                depot_id=depot.id,
                item=item_name,
                quantity=random.randint(0, 1000),
                unit=unit,
            ))
    db.commit()


def seed_incidents(db, count=20):
    for _ in range(count):
        template = random.choice(INCIDENT_TEMPLATES)
        description = template.format(place=fake.city(), n=random.randint(20, 500))
        db.add(models.Incident(
            title=description.split(",")[0][:150],
            region=random.choice(REGIONS),
            severity=random.randint(1, 5),
            description=description,
            status=random.choice(["open", "open", "open", "in_progress", "resolved"]),
        ))
    db.commit()


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        print("Seeding depots...")
        depots = seed_depots(db)
        print(f"  {len(depots)} depots created.")

        print("Seeding stock...")
        seed_stock(db, depots)
        print("  stock items created.")

        print("Seeding incidents...")
        seed_incidents(db)
        print("  20 incidents created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()