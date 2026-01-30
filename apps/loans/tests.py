from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from apps.customers.models import Customer
from .models import Loan
import json
from datetime import date


class LoanEligibilityTests(TestCase):
    """Test cases for loan eligibility check endpoint"""
    
    def setUp(self):
        """Set up test client and create test customer"""
        self.client = APIClient()
        self.eligibility_url = '/check-eligibility'
        
        # Create a test customer
        self.customer = Customer.objects.create(
            customer_id=1,
            first_name='Atif',
            last_name='S',
            age=25,
            monthly_salary=50000,
            phone_number='9876543210',
            approved_limit=1800000,
            current_debt=0
        )
    
    def test_check_eligibility_success(self):
        """Test successful loan eligibility check"""
        eligibility_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('customer_id', response.data)
        self.assertIn('approval', response.data)
        self.assertIn('interest_rate', response.data)
        self.assertIn('corrected_interest_rate', response.data)
        self.assertIn('tenure', response.data)
        self.assertIn('monthly_installment', response.data)
    
    def test_check_eligibility_customer_not_found(self):
        """Test eligibility check fails for non-existent customer"""
        eligibility_data = {
            "customer_id": 9999,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['approval'])
    
    def test_check_eligibility_returns_monthly_installment(self):
        """Test that monthly installment is calculated and returned"""
        eligibility_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        monthly_installment = response.data['monthly_installment']
        self.assertGreater(monthly_installment, 0)
    
    def test_check_eligibility_missing_customer_id(self):
        """Test eligibility check fails when customer_id is missing"""
        eligibility_data = {
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('customer_id', response.data)
    
    def test_check_eligibility_missing_loan_amount(self):
        """Test eligibility check fails when loan_amount is missing"""
        eligibility_data = {
            "customer_id": 1,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('loan_amount', response.data)
    
    def test_check_eligibility_missing_interest_rate(self):
        """Test eligibility check fails when interest_rate is missing"""
        eligibility_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "tenure": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('interest_rate', response.data)
    
    def test_check_eligibility_missing_tenure(self):
        """Test eligibility check fails when tenure is missing"""
        eligibility_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12
        }
        
        response = self.client.post(
            self.eligibility_url,
            data=json.dumps(eligibility_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('tenure', response.data)


class LoanCreationTests(TestCase):
    """Test cases for loan creation endpoint"""
    
    def setUp(self):
        """Set up test client and create test customer"""
        self.client = APIClient()
        self.create_loan_url = '/create-loan'
        
        # Create a test customer
        self.customer = Customer.objects.create(
            customer_id=1,
            first_name='Atif',
            last_name='S',
            age=25,
            monthly_salary=50000,
            phone_number='9876543210',
            approved_limit=1800000,
            current_debt=0
        )
    
    def test_create_loan_success(self):
        """Test successful loan creation for eligible customer"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('loan_id', response.data)
        self.assertEqual(response.data['customer_id'], 1)
        self.assertIn('loan_approved', response.data)
        self.assertIn('message', response.data)
        self.assertIn('monthly_installment', response.data)
    
    def test_create_loan_database_persistence(self):
        """Test that created loan is persisted in database"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        if response.data['loan_id'] is not None:
            loan_id = response.data['loan_id']
            # Verify loan exists in database
            loan = Loan.objects.get(loan_id=loan_id)
            self.assertEqual(loan.customer_id, 1)
            self.assertEqual(loan.loan_amount, 100000)
            self.assertEqual(loan.tenure, 12)
    
    def test_create_loan_sets_start_date(self):
        """Test that loan start_date is set to today"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        if response.data['loan_id'] is not None:
            loan_id = response.data['loan_id']
            loan = Loan.objects.get(loan_id=loan_id)
            self.assertEqual(loan.start_date, date.today())
    
    def test_create_loan_calculates_end_date(self):
        """Test that loan end_date is calculated based on tenure"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        if response.data['loan_id'] is not None:
            loan_id = response.data['loan_id']
            loan = Loan.objects.get(loan_id=loan_id)
            # End date should be approximately tenure months from start date
            self.assertGreater(loan.end_date, loan.start_date)
    
    def test_create_loan_initializes_emis_paid_on_time(self):
        """Test that emis_paid_on_time is initialized to 0"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        if response.data['loan_id'] is not None:
            loan_id = response.data['loan_id']
            loan = Loan.objects.get(loan_id=loan_id)
            self.assertEqual(loan.emis_paid_on_time, 0)
    
    def test_create_loan_missing_customer_id(self):
        """Test loan creation fails when customer_id is missing"""
        loan_data = {
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('customer_id', response.data)
    
    def test_create_loan_missing_loan_amount(self):
        """Test loan creation fails when loan_amount is missing"""
        loan_data = {
            "customer_id": 1,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('loan_amount', response.data)
    
    def test_create_loan_missing_interest_rate(self):
        """Test loan creation fails when interest_rate is missing"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('interest_rate', response.data)
    
    def test_create_loan_missing_tenure(self):
        """Test loan creation fails when tenure is missing"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('tenure', response.data)
    
    def test_create_loan_non_existent_customer(self):
        """Test loan creation fails for non-existent customer"""
        loan_data = {
            "customer_id": 9999,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['loan_approved'])
    
    def test_create_multiple_loans_for_same_customer(self):
        """Test creating multiple loans for the same customer"""
        loan_data_1 = {
            "customer_id": 1,
            "loan_amount": 50000,
            "interest_rate": 12,
            "tenure": 6
        }
        
        loan_data_2 = {
            "customer_id": 1,
            "loan_amount": 75000,
            "interest_rate": 14,
            "tenure": 12
        }
        
        response1 = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data_1),
            content_type='application/json'
        )
        
        response2 = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data_2),
            content_type='application/json'
        )
        
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        
        # If both approved, verify different loan IDs
        if response1.data['loan_id'] is not None and response2.data['loan_id'] is not None:
            self.assertNotEqual(response1.data['loan_id'], response2.data['loan_id'])
    
    def test_create_loan_calculates_monthly_repayment(self):
        """Test that monthly repayment is calculated for created loan"""
        loan_data = {
            "customer_id": 1,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        
        response = self.client.post(
            self.create_loan_url,
            data=json.dumps(loan_data),
            content_type='application/json'
        )
        
        if response.data['loan_id'] is not None:
            loan_id = response.data['loan_id']
            loan = Loan.objects.get(loan_id=loan_id)
            # Monthly repayment should be positive and reasonable
            self.assertGreater(loan.monthly_repayment, 0)
            # Should be less than full loan amount
            self.assertLess(loan.monthly_repayment, loan.loan_amount)
    
    def test_create_loan_with_different_interest_rates(self):
        """Test loan creation with various interest rates"""
        interest_rates = [8, 12, 16, 18, 20]
        
        for i, rate in enumerate(interest_rates):
            customer = Customer.objects.create(
                customer_id=100 + i,
                first_name=f'Customer{i}',
                last_name='Test',
                age=25,
                monthly_salary=50000,
                phone_number=f'987654321{i}',
                approved_limit=1800000,
                current_debt=0
            )
            
            loan_data = {
                "customer_id": 100 + i,
                "loan_amount": 100000,
                "interest_rate": rate,
                "tenure": 12
            }
            
            response = self.client.post(
                self.create_loan_url,
                data=json.dumps(loan_data),
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_loan_with_different_tenure(self):
        """Test loan creation with various tenure values"""
        tenures = [6, 12, 24, 36, 60]
        
        for i, tenure in enumerate(tenures):
            customer = Customer.objects.create(
                customer_id=200 + i,
                first_name=f'Customer{i}',
                last_name='Test',
                age=25,
                monthly_salary=50000,
                phone_number=f'998765432{i}',
                approved_limit=1800000,
                current_debt=0
            )
            
            loan_data = {
                "customer_id": 200 + i,
                "loan_amount": 100000,
                "interest_rate": 12,
                "tenure": tenure
            }
            
            response = self.client.post(
                self.create_loan_url,
                data=json.dumps(loan_data),
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
