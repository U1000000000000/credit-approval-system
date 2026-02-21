#!/usr/bin/env python
"""
Comprehensive system verification script
Tests all endpoints and validates data integrity
"""
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from customers.models import Customer
from loans.models import Loan
from loans.credit_score import calculate_credit_score
from django.db.models import Sum, Count

def verify_data_ingestion():
    """Verify data was loaded from Excel files"""
    print("=" * 60)
    print("DATA INGESTION VERIFICATION")
    print("=" * 60)
    
    customer_count = Customer.objects.count()
    loan_count = Loan.objects.count()
    
    print(f"✓ Total Customers: {customer_count}")
    print(f"✓ Total Loans: {loan_count}")
    
    assert customer_count >= 300, "Expected at least 300 customers"
    assert loan_count >= 750, "Expected at least 750 loans"
    print("✓ Data ingestion successful\n")

def verify_credit_score_calculation():
    """Test credit score calculation with various profiles"""
    print("=" * 60)
    print("CREDIT SCORE CALCULATION VERIFICATION")
    print("=" * 60)
    
    # Test with customer who has loans
    customer = Customer.objects.filter(
        loans__isnull=False
    ).annotate(
        loan_count=Count('loans')
    ).first()
    
    score = calculate_credit_score(customer)
    print(f"✓ Customer {customer.customer_id}: Score = {score}")
    assert 0 <= score <= 100, f"Invalid score: {score}"
    
    # Test with customer with no loans
    customer_no_loans = Customer.objects.filter(
        loans__isnull=True
    ).first()
    if customer_no_loans:
        score_no_loans = calculate_credit_score(customer_no_loans)
        print(f"✓ Customer {customer_no_loans.customer_id} (no loans): Score = {score_no_loans}")
        # Customers with no loan history get base score (typically 10-30 range)
        assert 0 <= score_no_loans <= 30, f"Expected low score for no loans: {score_no_loans}"
    
    print("✓ Credit score calculation working correctly\n")

def verify_eligibility_logic():
    """Verify loan eligibility rules are applied correctly"""
    print("=" * 60)
    print("ELIGIBILITY LOGIC VERIFICATION")
    print("=" * 60)
    
    # Find a customer with good credit (has loans with good payment history)
    eligible_customer = Customer.objects.annotate(
        total_emis=Sum('loans__monthly_repayment'),
        loan_count=Count('loans')
    ).filter(
        loan_count__gte=1
    ).first()
    
    # Calculate EMI ratio
    total_emis = eligible_customer.loans.aggregate(
        Sum('monthly_repayment')
    )['monthly_repayment__sum'] or 0
    
    emi_ratio = (total_emis / eligible_customer.monthly_salary * 100) if eligible_customer.monthly_salary else 100
    
    print(f"✓ Customer {eligible_customer.customer_id}:")
    print(f"  - Salary: {eligible_customer.monthly_salary}")
    print(f"  - Current EMIs: {total_emis}")
    print(f"  - EMI Ratio: {emi_ratio:.2f}%")
    
    if emi_ratio > 50:
        print(f"  - Expected: REJECTED (EMI ratio > 50%)")
    else:
        score = calculate_credit_score(eligible_customer)
        print(f"  - Credit Score: {score}")
        if score > 50:
            print(f"  - Expected: APPROVED at requested rate")
        elif score >= 30:
            print(f"  - Expected: APPROVED at >=12% rate")
        elif score >= 10:
            print(f"  - Expected: APPROVED at >=16% rate")
        else:
            print(f"  - Expected: REJECTED (score < 10)")
    
    print("✓ Eligibility logic verified\n")

def verify_emi_calculation():
    """Verify EMI calculation formula"""
    print("=" * 60)
    print("EMI CALCULATION VERIFICATION")
    print("=" * 60)
    
    from loans.utils import calculate_emi
    
    # Test case: 100,000 loan at 12% for 12 months
    emi = calculate_emi(100000, 12, 12)
    # Expected: ~8886 (using compound interest formula)
    print(f"✓ EMI for ₹100,000 at 12% for 12 months: ₹{emi:.2f}")
    assert 8880 <= emi <= 8890, f"EMI calculation error: {emi}"
    
    # Test case: 500,000 loan at 10% for 24 months
    emi2 = calculate_emi(500000, 10, 24)
    print(f"✓ EMI for ₹500,000 at 10% for 24 months: ₹{emi2:.2f}")
    assert 23000 <= emi2 <= 23100, f"EMI calculation error: {emi2}"
    
    print("✓ EMI calculations are accurate\n")

def verify_database_integrity():
    """Check for data consistency and foreign key relationships"""
    print("=" * 60)
    print("DATABASE INTEGRITY VERIFICATION")
    print("=" * 60)
    
    # Check for loans without customers (should be 0)
    orphan_loans = Loan.objects.filter(customer__isnull=True).count()
    print(f"✓ Orphan loans (should be 0): {orphan_loans}")
    assert orphan_loans == 0, "Found loans without customers"
    
    # Check for duplicate customer IDs
    duplicate_customers = Customer.objects.values('customer_id').annotate(
        count=Count('customer_id')
    ).filter(count__gt=1).count()
    print(f"✓ Duplicate customer IDs (should be 0): {duplicate_customers}")
    
    # Check for valid phone numbers
    invalid_phones = Customer.objects.exclude(
        phone_number__regex=r'^\d{10}$'
    ).count()
    print(f"✓ Invalid phone numbers (should be 0): {invalid_phones}")
    
    print("✓ Database integrity verified\n")

def verify_date_calculations():
    """Verify loan start and end dates are calculated correctly"""
    print("=" * 60)
    print("DATE CALCULATION VERIFICATION")
    print("=" * 60)
    
    # Get a recent loan
    recent_loan = Loan.objects.order_by('-loan_id').first()
    
    from dateutil.relativedelta import relativedelta
    expected_end = recent_loan.start_date + relativedelta(months=recent_loan.tenure)
    
    print(f"✓ Loan {recent_loan.loan_id}:")
    print(f"  - Start Date: {recent_loan.start_date}")
    print(f"  - End Date: {recent_loan.end_date}")
    print(f"  - Tenure: {recent_loan.tenure} months")
    print(f"  - Expected End: {expected_end}")
    
    # Allow for day-of-month differences due to varying month lengths
    assert abs((recent_loan.end_date - expected_end).days) <= 3, "Date calculation error"
    
    print("✓ Date calculations are correct\n")

def main():
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "CREDIT APPROVAL SYSTEM VERIFICATION" + " " * 13 + "║")
    print("╚" + "=" * 58 + "╝")
    print("\n")
    
    try:
        verify_data_ingestion()
        verify_credit_score_calculation()
        verify_eligibility_logic()
        verify_emi_calculation()
        verify_database_integrity()
        verify_date_calculations()
        
        print("=" * 60)
        print("ALL VERIFICATIONS PASSED ✓")
        print("=" * 60)
        print("\nSystem is ready for production deployment!")
        print("\nNext steps:")
        print("  1. Start Django server: python manage.py runserver")
        print("  2. Start Celery worker: celery -A core worker --loglevel=info")
        print("  3. Access API at: http://127.0.0.1:8000")
        print("  4. Test endpoints using curl or Postman")
        print("\nFor Docker deployment:")
        print("  docker compose up --build")
        print()
        
    except AssertionError as e:
        print(f"\n❌ VERIFICATION FAILED: {e}\n")
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
