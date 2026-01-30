from django.contrib import admin
from .models import Loan

@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('loan_id', 'customer', 'loan_amount', 'interest_rate', 'monthly_repayment', 'tenure', 'emis_paid_on_time')
    list_filter = ('emis_paid_on_time',)
    search_fields = ('loan_id', 'customer__first_name', 'customer__last_name')
