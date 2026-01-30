from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer
from .serializers import RegisterRequestSerializer, CustomerRegistrationSerializer
import math

class RegisterCustomerView(APIView):
    def post(self, request):
        serializer = RegisterRequestSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            

            monthly_salary = data['monthly_income']
            calc_limit = 36 * monthly_salary
            
            limit = round((monthly_salary * 36) / 100000) * 100000
        
            max_id = Customer.objects.aggregate(max_id=models.Max('customer_id'))['max_id'] or 0
            new_id = max_id + 1
            
            customer = Customer.objects.create(
                customer_id=new_id,
                first_name=data['first_name'],
                last_name=data['last_name'],
                age=data['age'],
                monthly_salary=monthly_salary,
                approved_limit=limit,
                phone_number=str(data['phone_number']),
                current_debt=0
            )
            
            response_serializer = CustomerRegistrationSerializer(customer)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from django.db import models
