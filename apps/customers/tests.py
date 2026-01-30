from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Customer
import json


class CustomerRegistrationTests(TestCase):
    """Test cases for customer registration endpoint"""
    
    def setUp(self):
        """Set up test client"""
        self.client = APIClient()
        self.register_url = '/register'
    
    def test_customer_registration_success(self):
        """Test successful customer registration with valid data"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('customer_id', response.data)
        self.assertEqual(response.data['name'], 'Atif S')
        self.assertEqual(response.data['age'], 25)
        self.assertEqual(response.data['monthly_income'], 50000)
        self.assertEqual(response.data['phone_number'], '9876543210')
    
    def test_customer_approved_limit_calculation(self):
        """Test that approved limit is calculated correctly (36 * monthly_salary rounded to nearest lakh)"""
        customer_data = {
            "first_name": "John",
            "last_name": "Doe",
            "age": 30,
            "monthly_income": 50000,
            "phone_number": 9123456789
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        # 36 * 50000 = 1800000, rounded to nearest lakh = 1800000
        expected_limit = round((36 * 50000) / 100000) * 100000
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['approved_limit'], expected_limit)
    
    def test_customer_registration_missing_first_name(self):
        """Test registration fails when first_name is missing"""
        customer_data = {
            "last_name": "S",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('first_name', response.data)
    
    def test_customer_registration_missing_last_name(self):
        """Test registration fails when last_name is missing"""
        customer_data = {
            "first_name": "Atif",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('last_name', response.data)
    
    def test_customer_registration_missing_age(self):
        """Test registration fails when age is missing"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', response.data)
    
    def test_customer_registration_missing_monthly_income(self):
        """Test registration fails when monthly_income is missing"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": 25,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('monthly_income', response.data)
    
    def test_customer_registration_missing_phone_number(self):
        """Test registration fails when phone_number is missing"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": 25,
            "monthly_income": 50000
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('phone_number', response.data)
    
    def test_customer_registration_invalid_age_type(self):
        """Test registration fails when age is not an integer"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": "twenty-five",
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', response.data)
    
    def test_customer_registration_invalid_phone_number_type(self):
        """Test registration fails when phone_number is not an integer"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": "abc"
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('phone_number', response.data)
    
    def test_customer_database_persistence(self):
        """Test that registered customer is persisted in database"""
        customer_data = {
            "first_name": "Ram",
            "last_name": "Kumar",
            "age": 35,
            "monthly_income": 75000,
            "phone_number": 8765432109
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        customer_id = response.data['customer_id']
        
        # Verify customer exists in database
        customer = Customer.objects.get(customer_id=customer_id)
        self.assertEqual(customer.first_name, 'Ram')
        self.assertEqual(customer.last_name, 'Kumar')
        self.assertEqual(customer.age, 35)
        self.assertEqual(customer.monthly_salary, 75000)
        self.assertEqual(customer.phone_number, '8765432109')
    
    def test_multiple_customer_registrations(self):
        """Test registering multiple customers"""
        customer1_data = {
            "first_name": "Customer",
            "last_name": "One",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        customer2_data = {
            "first_name": "Customer",
            "last_name": "Two",
            "age": 30,
            "monthly_income": 60000,
            "phone_number": 9876543211
        }
        
        response1 = self.client.post(
            self.register_url,
            data=json.dumps(customer1_data),
            content_type='application/json'
        )
        
        response2 = self.client.post(
            self.register_url,
            data=json.dumps(customer2_data),
            content_type='application/json'
        )
        
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        
        # Verify different customer IDs
        self.assertNotEqual(response1.data['customer_id'], response2.data['customer_id'])
        
        # Verify both exist in database
        self.assertEqual(Customer.objects.count(), 2)
    
    def test_customer_current_debt_initialized_to_zero(self):
        """Test that current_debt is initialized to zero for new customers"""
        customer_data = {
            "first_name": "Atif",
            "last_name": "S",
            "age": 25,
            "monthly_income": 50000,
            "phone_number": 9876543210
        }
        
        response = self.client.post(
            self.register_url,
            data=json.dumps(customer_data),
            content_type='application/json'
        )
        
        customer_id = response.data['customer_id']
        customer = Customer.objects.get(customer_id=customer_id)
        
        self.assertEqual(customer.current_debt, 0)
