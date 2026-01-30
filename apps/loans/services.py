from apps.customers.models import Customer
from apps.loans.models import Loan
from datetime import date
from django.db.models import Sum

def calculate_credit_score(customer_id):
    customer = Customer.objects.get(customer_id=customer_id)
    loans = Loan.objects.filter(customer_id=customer_id)

    
    current_loans = loans.filter(end_date__gte=date.today())
    total_current_loan_amount = current_loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
    
    if total_current_loan_amount > customer.approved_limit:
        return 0
    
    score = 0
    
   
    paid_on_time_count = 0
    for loan in loans:
        if loan.emis_paid_on_time >= loan.tenure:
            paid_on_time_count += 1
            
    
    score += min(paid_on_time_count * 10, 40)
    
    
    num_loans = loans.count()
    score += min(num_loans * 5, 20)
    
    
    current_year = date.today().year
    loans_this_year = loans.filter(start_date__year=current_year).count()
    if loans_this_year > 0:
        score += 10 
        
    
    total_volume = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
    if total_volume > 500000: # 5 Lakhs
        score += 10
    elif total_volume > 100000:
        score += 5
        

    return min(score, 100)

def check_loan_eligibility(customer_id, loan_amount, interest_rate, tenure):
    try:
        customer = Customer.objects.get(customer_id=customer_id)
    except Customer.DoesNotExist:
        return False, interest_rate, "Customer not found"
        
    credit_score = calculate_credit_score(customer_id)
    
    loans = Loan.objects.filter(customer_id=customer_id, end_date__gte=date.today())
    current_emis = loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
    
    if current_emis > (0.5 * customer.monthly_salary):
        return False, interest_rate, "High EMI burden"
        
    approved = False
    corrected_interest_rate = interest_rate
    
    if credit_score > 50:
        approved = True
        
    elif 50 >= credit_score > 30:
        if interest_rate < 12:
            corrected_interest_rate = 12.0
        approved = True
    elif 30 >= credit_score > 10:
        if interest_rate < 16:
            corrected_interest_rate = 16.0
        approved = True
    else: # <= 10
        approved = False
        return False, interest_rate, "Low credit score"
        
    return approved, corrected_interest_rate, "Approved"
