
from datetime import date
from dateutil.relativedelta import relativedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from customers.models import Customer
from .eligibility import check_loan_eligibility
from .models import Loan
from .utils import calculate_emi


class ViewLoanView(APIView):
	def get(self, request, loan_id):
		from .models import Loan
		try:
			loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
		except Loan.DoesNotExist:
			return Response({'error': 'Loan not found'}, status=status.HTTP_404_NOT_FOUND)
		customer = loan.customer
		return Response({
			'loan_id': loan.loan_id,
			'customer': {
				'id': customer.customer_id,
				'first_name': customer.first_name,
				'last_name': customer.last_name,
				'phone_number': customer.phone_number,
				'age': customer.age,
			},
			'loan_amount': loan.loan_amount,
			'interest_rate': loan.interest_rate,
			'monthly_installment': loan.monthly_repayment,
			'tenure': loan.tenure,
		}, status=status.HTTP_200_OK)

class ViewLoansByCustomerView(APIView):
	def get(self, request, customer_id):
		loans = Loan.objects.filter(customer__customer_id=customer_id)
		loan_list = []
		for loan in loans:
			repayments_left = max(loan.tenure - loan.emis_paid_on_time, 0)
			loan_list.append({
				'loan_id': loan.loan_id,
				'loan_amount': loan.loan_amount,
				'interest_rate': loan.interest_rate,
				'monthly_installment': loan.monthly_repayment,
				'repayments_left': repayments_left,
			})
		return Response(loan_list, status=status.HTTP_200_OK)


class CreateLoanView(APIView):
	def post(self, request):
		customer_id = request.data.get('customer_id')
		loan_amount = request.data.get('loan_amount')
		interest_rate = request.data.get('interest_rate')
		tenure = request.data.get('tenure')
		try:
			customer = Customer.objects.get(customer_id=customer_id)
		except Customer.DoesNotExist:
			return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
		result = check_loan_eligibility(customer, float(loan_amount), float(interest_rate), int(tenure))
		if not result['approval']:
			return Response({
				'loan_id': None,
				'customer_id': customer_id,
				'loan_approved': False,
				'message': result['reason'],
				'monthly_installment': None,
			}, status=status.HTTP_200_OK)
		start_date = date.today()
		end_date = start_date + relativedelta(months=int(tenure))
		loan = Loan.objects.create(
			customer=customer,
			loan_amount=float(loan_amount),
			tenure=int(tenure),
			interest_rate=result['corrected_interest_rate'],
			monthly_repayment=result['monthly_installment'],
			emis_paid_on_time=0,
			start_date=start_date,
			end_date=end_date,
		)
		return Response({
			'loan_id': loan.loan_id,
			'customer_id': customer_id,
			'loan_approved': True,
			'message': 'Loan approved successfully',
			'monthly_installment': loan.monthly_repayment,
		}, status=status.HTTP_201_CREATED)


class CheckEligibilityView(APIView):
	def post(self, request):
		customer_id = request.data.get('customer_id')
		loan_amount = request.data.get('loan_amount')
		interest_rate = request.data.get('interest_rate')
		tenure = request.data.get('tenure')
		try:
			customer = Customer.objects.get(customer_id=customer_id)
		except Customer.DoesNotExist:
			return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
		result = check_loan_eligibility(customer, float(loan_amount), float(interest_rate), int(tenure))
		return Response({
			'customer_id': customer_id,
			'approval': result['approval'],
			'interest_rate': float(interest_rate),
			'corrected_interest_rate': result['corrected_interest_rate'],
			'tenure': int(tenure),
			'monthly_installment': result['monthly_installment'],
		}, status=status.HTTP_200_OK)
