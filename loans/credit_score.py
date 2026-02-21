from datetime import date
from .models import Loan

def calculate_credit_score(customer):
    loans = Loan.objects.filter(customer=customer)
    total_emis = sum(loan.tenure for loan in loans)
    paid_on_time = sum(loan.emis_paid_on_time for loan in loans)
    ratio = paid_on_time / total_emis if total_emis > 0 else 0

    num_loans = loans.count()
    current_year = date.today().year
    loans_this_year = loans.filter(start_date__year=current_year).count()
    total_volume = sum(loan.loan_amount for loan in loans)

    active_loans = loans.filter(end_date__gte=date.today())
    current_loan_sum = sum(l.loan_amount for l in active_loans)
    if current_loan_sum > customer.approved_limit:
        return 0

    score = (
        ratio * 40 +
        max(0, 20 - num_loans * 2) +
        min(loans_this_year * 5, 15) +
        min(total_volume / customer.approved_limit * 15, 15)
    )
    return min(100, max(0, round(score)))
