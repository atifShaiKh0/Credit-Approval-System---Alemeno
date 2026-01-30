from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Loan
from apps.customers.models import Customer
from .serializers import (
    EligibilityCheckSerializer, EligibilityResponseSerializer,
    LoanCreateSerializer, LoanResponseSerializer,
    LoanDetailSerializer, LoanItemSerializer
)
from .services import check_loan_eligibility
import math
from datetime import date, timedelta
from django.db import models

class CheckEligibilityView(APIView):
    def post(self, request):
        serializer = EligibilityCheckSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            customer_id = data['customer_id']
            loan_amount = data['loan_amount']
            interest_rate = data['interest_rate']
            tenure = data['tenure']
            
            approved, corrected_rate, message = check_loan_eligibility(
                customer_id, loan_amount, interest_rate, tenure
            )
            
            if approved:
                r = corrected_rate / 12 / 100
                n = tenure
                if r > 0:
                    emi = loan_amount * r * (1+r)**n / ((1+r)**n - 1)
                else:
                    emi = loan_amount / n
            else:
                emi = 0
            
            response_data = {
                'customer_id': customer_id,
                'approval': approved,
                'interest_rate': interest_rate,
                'corrected_interest_rate': corrected_rate,
                'tenure': tenure,
                'monthly_installment': emi
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CreateLoanView(APIView):
    def post(self, request):
        serializer = LoanCreateSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            customer_id = data['customer_id']
            loan_amount = data['loan_amount']
            interest_rate = data['interest_rate']
            tenure = data['tenure']
            
            approved, corrected_rate, message = check_loan_eligibility(
                customer_id, loan_amount, interest_rate, tenure
            )
            
            loan_id = None
            emi = 0
            
            if approved:
                r = corrected_rate / 12 / 100
                n = tenure
                if r > 0:
                    emi = loan_amount * r * (1+r)**n / ((1+r)**n - 1)
                else:
                    emi = loan_amount / n
                
                # Create Loan
                max_id = Loan.objects.aggregate(max_id=models.Max('loan_id'))['max_id'] or 0
                loan_id = max_id + 1
                
                Loan.objects.create(
                    loan_id=loan_id,
                    customer_id=customer_id,
                    loan_amount=loan_amount,
                    tenure=tenure,
                    interest_rate=corrected_rate,
                    monthly_repayment=emi,
                    emis_paid_on_time=0,
                    start_date=date.today(),
                    end_date=date.today() + timedelta(days=tenure*30) # approx
                )
            
            response_data = {
                'loan_id': loan_id,
                'customer_id': customer_id,
                'loan_approved': approved,
                'message': message,
                'monthly_installment': emi
            }
            return Response(response_data, status=status.HTTP_201_CREATED if approved else status.HTTP_200_OK)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ViewLoanDetailView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
            serializer = LoanDetailSerializer(loan)
            return Response(serializer.data)
        except Loan.DoesNotExist:
            return Response({"error": "Loan not found"}, status=status.HTTP_404_NOT_FOUND)

class ViewLoansByCustomerView(APIView):
    def get(self, request, customer_id):
        loans = Loan.objects.filter(customer_id=customer_id)
        if not loans.exists():
             
             pass
        serializer = LoanItemSerializer(loans, many=True)
        return Response(serializer.data)
