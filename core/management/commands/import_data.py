# d:\docker\core\management\commands\import_data.py

from django.core.management.base import BaseCommand
import pandas as pd
from core.models import Customer, Loan
from django.utils.dateparse import parse_date
from datetime import datetime

class Command(BaseCommand):
    help = 'Import customer and loan data from Excel files'

    def handle(self, *args, **kwargs):
        # Update these paths as needed
        customer_file = 'data/customer_data.xlsx'
        loan_file = 'data/loan_data.xlsx'

        # Import customers
        df_cust = pd.read_excel(customer_file)
        for _, row in df_cust.iterrows():
            Customer.objects.update_or_create(
                customer_id=row['customer_id'],
                defaults={
                    'first_name': row['first_name'],
                    'last_name': row['last_name'],
                    'phone_number': str(row['phone_number']),
                    'age': row['age'],
                    'monthly_salary': row['monthly_salary'],
                    'approved_limit': row['approved_limit'],
                    'current_debt': row['current_debt'],
                }
            )

        # Import loans
        df_loan = pd.read_excel(loan_file)
        for _, row in df_loan.iterrows():
            customer = Customer.objects.get(customer_id=row['customer id'])
            raw_start = row['start date']
            raw_end = row['end date']
            # Robust date parsing
            def excel_date_to_date(val):
                if isinstance(val, datetime):
                    return val.date()
                if isinstance(val, float) or isinstance(val, int):
                    try:
                        return pd.to_datetime(val, unit='d', origin='1899-12-30').date()
                    except Exception:
                        return None
                for fmt in ('%m/%d/%Y', '%m/%d/%y'):
                    try:
                        return pd.to_datetime(val, format=fmt).date()
                    except Exception:
                        continue
                try:
                    return pd.to_datetime(val).date()
                except Exception:
                    return None
            start_date = excel_date_to_date(raw_start)
            end_date = excel_date_to_date(raw_end)
            if not start_date or not end_date:
                print(f"Skipping loan id {row['loan id']} due to missing dates. Raw start: {raw_start}, Raw end: {raw_end}")
                continue
            Loan.objects.update_or_create(
                loan_id=row['loan id'],
                defaults={
                    'customer': customer,
                    'loan_amount': row['loan amount'],
                    'tenure': row['tenure'],
                    'interest_rate': row['interest rate'],
                    'monthly_repayment': row['monthly repayment (emi)'],
                    'emis_paid_on_time': row['EMIs paid on time'],
                    'start_date': start_date,
                    'end_date': end_date,
                }
            )

        self.stdout.write(self.style.SUCCESS('Data import complete!'))