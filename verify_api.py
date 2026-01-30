import os
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'credit_system.settings')
django.setup()

from rest_framework.test import APIClient

def run_tests():
    client = APIClient()
    
    print("--- Testing /register ---")
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "age": 30,
        "monthly_income": 50000,
        "phone_number": 9876543210
    }
    response = client.post('/register', data, format='json')
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.data, indent=2))
    
    if response.status_code == 201:
        customer_id = response.data['customer_id']
        
        # Seed Past Loans to improve credit score
        from apps.loans.models import Loan
        from apps.customers.models import Customer
        from datetime import date, timedelta
        
        customer = Customer.objects.get(customer_id=customer_id)
        # Create a past loan fully paid
        Loan.objects.create(
            loan_id=1001,
            customer=customer,
            loan_amount=20000,
            tenure=12,
            interest_rate=10,
            monthly_repayment=2000,
            emis_paid_on_time=12, # Fully paid on time
            start_date=date.today() - timedelta(days=400),
            end_date=date.today() - timedelta(days=40)
        )
        # Create another one
        Loan.objects.create(
            loan_id=1002,
            customer=customer,
            loan_amount=50000,
            tenure=12,
            interest_rate=10,
            monthly_repayment=5000,
            emis_paid_on_time=12,
            start_date=date.today() - timedelta(days=400),
            end_date=date.today() - timedelta(days=40)
        )
        print("Seeded past loans for credit score boost.")
        
        print("\n--- Testing /check-eligibility ---")
        loan_data = {
            "customer_id": customer_id,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        response = client.post('/check-eligibility', loan_data, format='json')
        print("Status:", response.status_code)
        print("Response:", json.dumps(response.data, indent=2))
        
        print("\n--- Testing /create-loan ---")
        response = client.post('/create-loan', loan_data, format='json')
        print("Status:", response.status_code)
        print("Response:", json.dumps(response.data, indent=2))
        
        if response.status_code == 201 and response.data.get('loan_id'):
            loan_id = response.data['loan_id']
            
            print(f"\n--- Testing /view-loan/{loan_id} ---")
            response = client.get(f'/view-loan/{loan_id}')
            print("Status:", response.status_code)
            print("Response:", json.dumps(response.data, indent=2))
            
            print(f"\n--- Testing /view-loans/{customer_id} ---")
            response = client.get(f'/view-loans/{customer_id}')
            print("Status:", response.status_code)
            print("Response:", json.dumps(response.data, indent=2))
            
    else:
        print("Registration failed, skipping subsequent tests.")

if __name__ == "__main__":
    run_tests()
