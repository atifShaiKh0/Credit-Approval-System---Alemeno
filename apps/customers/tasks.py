from celery import shared_task
import pandas as pd
from .models import Customer
from apps.loans.models import Loan
import os

@shared_task
def ingest_data():
    base_dir = os.getcwd()
    customer_file = os.path.join(base_dir, 'customer_data.xlsx')
    loan_file = os.path.join(base_dir, 'loan_data.xlsx')

    # Ingest Customers
    if os.path.exists(customer_file):
        df_customers = pd.read_excel(customer_file)
        customers_to_create = []
        for index, row in df_customers.iterrows():
            customer = Customer(
                customer_id=row['Customer ID'],
                first_name=row['First Name'],
                last_name=row['Last Name'],
                phone_number=str(row['Phone Number']),
                monthly_salary=row['Monthly Salary'],
                approved_limit=row['Approved Limit'],
                age=row['Age'],
                current_debt=0  # Default as not in excel
            )
            customers_to_create.append(customer)
        
        Customer.objects.bulk_create(customers_to_create, ignore_conflicts=True)
        print(f"Ingested {len(customers_to_create)} customers.")

    # Ingest Loans
    if os.path.exists(loan_file):
        df_loans = pd.read_excel(loan_file)
        loans_to_create = []
        for index, row in df_loans.iterrows():
            try:
                customer = Customer.objects.get(customer_id=row['Customer ID'])
                loan = Loan(
                    loan_id=row['Loan ID'],
                    customer=customer,
                    loan_amount=row['Loan Amount'],
                    tenure=row['Tenure'],
                    interest_rate=row['Interest Rate'],
                    monthly_repayment=row['Monthly payment'],
                    emis_paid_on_time=row['EMIs paid on Time'],
                    start_date=row['Date of Approval'],
                    end_date=row['End Date']
                )
                loans_to_create.append(loan)
            except Customer.DoesNotExist:
                print(f"Customer {row['Customer ID']} not found for loan {row['Loan ID']}")

        Loan.objects.bulk_create(loans_to_create, ignore_conflicts=True)
        print(f"Ingested {len(loans_to_create)} loans.")
