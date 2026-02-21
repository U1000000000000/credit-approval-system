from datetime import date
from .models import Loan
from .credit_score import calculate_credit_score
from .utils import calculate_emi

def check_loan_eligibility(customer, loan_amount, interest_rate, tenure):
    score = calculate_credit_score(customer)
    today = date.today()
    active_loans = Loan.objects.filter(customer=customer, end_date__gte=today)
    current_emis = sum(l.monthly_repayment for l in active_loans)
    if current_emis > 0.5 * customer.monthly_salary:
        return {
            'approval': False,
            'reason': 'Current EMIs exceed 50% of monthly salary',
            'corrected_interest_rate': None,
            'monthly_installment': None,
        }

    if score > 50:
        min_rate = 0
    elif score > 30:
        min_rate = 12
    elif score > 10:
        min_rate = 16
    else:
        return {
            'approval': False,
            'reason': 'Credit score too low',
            'corrected_interest_rate': None,
            'monthly_installment': None,
        }

    corrected_rate = max(interest_rate, min_rate)
    approved = interest_rate >= min_rate
    emi = calculate_emi(loan_amount, corrected_rate, tenure)
    return {
        'approval': approved,
        'corrected_interest_rate': corrected_rate,
        'monthly_installment': emi,
        'reason': None if approved else f'Interest rate too low, minimum required: {min_rate}%',
    }
