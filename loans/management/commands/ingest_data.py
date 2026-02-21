from django.core.management.base import BaseCommand
from loans.tasks import ingest_customer_data, ingest_loan_data
import os

class Command(BaseCommand):
    help = 'Ingests customer and loan data from Excel files using Celery tasks.'

    def handle(self, *args, **options):
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) )
        customer_path = os.path.join(base, 'data', 'customer_data.xlsx')
        loan_path = os.path.join(base, 'data', 'loan_data.xlsx')
        ingest_customer_data.delay(customer_path)
        ingest_loan_data.delay(loan_path)
        self.stdout.write(self.style.SUCCESS('Ingestion tasks triggered.'))
