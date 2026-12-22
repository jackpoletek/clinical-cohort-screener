import hashlib
import random
import uuid
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from faker import Faker

from apps.patients.models import ClinicalCondition, Patient

fake = Faker()

CONDITIONS = [
    ("44054006", "Type 2 Diabetes"),
    ("230690007", "Stroke"),
    ("38341003", "Hypertension"),
]


class Command(BaseCommand):
    help = "Create synthetic patient records"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=100)

    def handle(self, *args, **options):
        count = options["count"]

        if count < 1:
            self.stderr.write("Count must be greater than zero.")
            return

        records = []

        for _ in range(count):
            identifier = hashlib.sha256(uuid.uuid4().bytes).hexdigest()
            dob = date.today() - timedelta(days=random.randint(18 * 365, 85 * 365))

            records.append(
                {
                    "nhs_number_hash": identifier,
                    "date_of_birth": dob,
                    "biological_sex": random.choice(["M", "F", "U"]),
                    "gp_site_code": fake.bothify(text="GP-####"),
                }
            )

        patients = Patient.objects.bulk_create(
            [Patient(**record) for record in records],
            batch_size=500,
        )

        conditions = []

        for patient in patients:
            if random.random() < 0.5:
                code, description = random.choice(CONDITIONS)
                conditions.append(
                    ClinicalCondition(
                        patient=patient,
                        snomed_code=code,
                        description=description,
                        recorded_date=date.today(),
                    )
                )

        if conditions:
            ClinicalCondition.objects.bulk_create(conditions, batch_size=500)

        self.stdout.write(f"Created {len(patients)} synthetic patients.")
