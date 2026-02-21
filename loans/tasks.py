from celery import shared_task
from openpyxl import load_workbook
from customers.models import Customer
from .models import Loan
from datetime import datetime

@shared_task
def ingest_customer_data(filepath):
    wb = load_workbook(filepath)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    header = rows[0]
    for row in rows[1:]:
        if not row[0] or not row[1] or not row[2]:
            continue
        Customer.objects.update_or_create(
            customer_id=row[0],
            defaults={
                'first_name': row[1],
                'last_name': row[2],
                'age': row[3],
                'phone_number': row[4],
                'monthly_salary': row[5],
                'approved_limit': row[6],
            }
        )

@shared_task
def ingest_loan_data(filepath):
    wb = load_workbook(filepath)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    header = rows[0]
    for row in rows[1:]:
        if not row[0] or not row[1]:
            continue
        try:
            customer = Customer.objects.get(customer_id=row[0])
            Loan.objects.update_or_create(
                loan_id=row[1],
                defaults={
                    'customer': customer,
                    'loan_amount': row[2],
                    'tenure': row[3],
                    'interest_rate': row[4],
                    'monthly_repayment': row[5],
                    'emis_paid_on_time': row[6],
                    'start_date': row[7] if isinstance(row[7], datetime) else datetime.strptime(row[7], '%Y-%m-%d'),
                    'end_date': row[8] if isinstance(row[8], datetime) else datetime.strptime(row[8], '%Y-%m-%d'),
                }
            )
        except Customer.DoesNotExist:
            continue
