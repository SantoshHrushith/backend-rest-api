from django.shortcuts import render
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Customer, Loan
from django.db.models import Sum
import math
from datetime import date, timedelta

class RegisterView(APIView):
    def post(self, request):
        data = request.data.copy()
        phone_number = data.get('phone_number')
        if Customer.objects.filter(phone_number=phone_number).exists():
            return Response({'error': 'User already exists with this phone number.'}, status=status.HTTP_400_BAD_REQUEST)
        salary = int(data.get('monthly_income'))
        approved_limit = int(round((36 * salary) / 100000.0)) * 100000
        customer = Customer.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            age=data['age'],
            monthly_salary=salary,
            approved_limit=approved_limit,
            phone_number=phone_number,
        )

        resp = {
            "customer_id": customer.customer_id,
            "name": f"{customer.first_name} {customer.last_name}",
            "age": customer.age,
            "monthly_income": customer.monthly_salary,
            "approved_limit": customer.approved_limit,
            "phone_number": customer.phone_number
        }
        return Response(resp, status=status.HTTP_201_CREATED)

class CheckEligibilityView(APIView):
    def post(self, request):
        data = request.data
        required_fields = ['customer_id', 'loan_amount', 'interest_rate', 'tenure']
        missing = [field for field in required_fields if data.get(field) is None]
        if missing:
            return Response({'error': f"Missing required field(s): {', '.join(missing)}"}, status=400)
        customer_id = data.get('customer_id')
        loan_amount = float(data.get('loan_amount'))
        interest_rate = float(data.get('interest_rate'))
        tenure = int(data.get('tenure'))
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=404)

        # Calculate credit score and log all variables
        loans = Loan.objects.filter(customer=customer)
        total_loans = loans.count()
        current_year = 2025  # You can use datetime.now().year
        current_year_loans = loans.filter(start_date__year=current_year).count()
        total_approved_volume = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        total_current_loans = loans.filter(end_date__gte='2025-01-01').aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        total_emis = loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
        on_time_loans = loans.aggregate(Sum('emis_paid_on_time'))['emis_paid_on_time__sum'] or 0
        credit_score = 100
        log = {
            'total_loans': total_loans,
            'current_year_loans': current_year_loans,
            'total_approved_volume': total_approved_volume,
            'total_current_loans': total_current_loans,
            'total_emis': total_emis,
            'on_time_loans': on_time_loans,
            'approved_limit': customer.approved_limit,
            'monthly_salary': customer.monthly_salary,
        }
        # Deduct for number of loans
        if total_loans > 0:
            credit_score -= (total_loans * 2)
        # Add for current year loan activity
        if current_year_loans > 0:
            credit_score += (current_year_loans * 2)
        # Add for approved volume
        if total_approved_volume > 0:
            credit_score += min(10, total_approved_volume // 100000)
        # Add for on-time EMIs
        if on_time_loans and total_loans:
            credit_score += int((on_time_loans / (total_loans * tenure)) * 20)
        # If sum of current loans > approved limit, credit score = 0
        if total_current_loans > customer.approved_limit:
            credit_score = 0
            reason = "Current loans exceed approved limit. Credit score set to 0."
        else:
            reason = ""
        # If sum of all current EMIs > 50% of monthly salary, do not approve
        if total_emis and total_emis > 0.5 * customer.monthly_salary:
            credit_score = 0
            reason = "Current EMIs exceed 50% of monthly salary. Credit score set to 0."
        log['final_credit_score'] = credit_score
        approval = False
        corrected_interest_rate = interest_rate
        message = ""
        # Approval logic based on credit score
        if credit_score > 50:
            approval = True
        elif 50 >= credit_score > 30:
            if interest_rate > 12:
                approval = True
            else:
                corrected_interest_rate = 12.0
                approval = True
                message = f"Interest rate corrected to {corrected_interest_rate}% as per credit policy."
        elif 30 >= credit_score > 10:
            if interest_rate > 16:
                approval = True
            else:
                corrected_interest_rate = 16.0
                approval = True
                message = f"Interest rate corrected to {corrected_interest_rate}% as per credit policy."
        else:
            approval = False
            if not reason:
                reason = "Credit score too low for loan approval."
        # Compound interest EMI calculation
        r = corrected_interest_rate / (12 * 100)
        emi = (loan_amount * r * math.pow(1 + r, tenure)) / (math.pow(1 + r, tenure) - 1) if r > 0 else loan_amount / tenure
        log['emi'] = round(emi, 2)
        # If not approved, add reason to message
        if not approval:
            message = reason
        return Response({
            'customer_id': customer_id,
            'approval': approval,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_installment': round(emi, 2)
        })

class CreateLoanView(APIView):
    def post(self, request):
        data = request.data
        customer_id = data.get('customer_id')
        loan_amount = float(data.get('loan_amount'))
        interest_rate = float(data.get('interest_rate'))
        tenure = int(data.get('tenure'))
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=404)

        # Check eligibility using the same logic as /check-eligibility
        loans = Loan.objects.filter(customer=customer)
        total_loans = loans.count()
        current_year = date.today().year
        current_year_loans = loans.filter(start_date__year=current_year).count()
        total_approved_volume = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        total_current_loans = loans.filter(end_date__gte=date.today()).aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
        total_emis = loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
        on_time_loans = loans.aggregate(Sum('emis_paid_on_time'))['emis_paid_on_time__sum'] or 0
        credit_score = 100
        if total_loans > 0:
            credit_score -= (total_loans * 2)
        if current_year_loans > 0:
            credit_score += (current_year_loans * 2)
        if total_approved_volume > 0:
            credit_score += min(10, total_approved_volume // 100000)
        if on_time_loans and total_loans:
            credit_score += int((on_time_loans / (total_loans * tenure)) * 20)
        if total_current_loans > customer.approved_limit:
            credit_score = 0
        if total_emis and total_emis > 0.5 * customer.monthly_salary:
            credit_score = 0
        approval = False
        corrected_interest_rate = interest_rate
        if credit_score > 50:
            approval = True
        elif 50 >= credit_score > 30:
            if interest_rate > 12:
                approval = True
            else:
                corrected_interest_rate = 12.0
        elif 30 >= credit_score > 10:
            if interest_rate > 16:
                approval = True
            else:
                corrected_interest_rate = 16.0
        else:
            approval = False
        # Compound interest EMI calculation
        r = corrected_interest_rate / (12 * 100)
        emi = (loan_amount * r * math.pow(1 + r, tenure)) / (math.pow(1 + r, tenure) - 1) if r > 0 else loan_amount / tenure
        if not approval:
            return Response({
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': 'Loan not approved based on eligibility criteria.',
                'monthly_installment': round(emi, 2)
            }, status=200)
        # Set start_date as today, end_date as today + tenure months (accurate)
        from dateutil.relativedelta import relativedelta
        start_date = date.today()
        end_date = start_date + relativedelta(months=tenure)
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=loan_amount,
            tenure=tenure,
            interest_rate=corrected_interest_rate,
            monthly_repayment=emi,
            emis_paid_on_time=0,
            start_date=start_date,
            end_date=end_date
        )
        return Response({
            'loan_id': loan.loan_id,
            'customer_id': customer_id,
            'loan_approved': True,
            'message': 'Loan approved.',
            'monthly_installment': round(emi, 2)
        }, status=201)

class ViewLoanView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(loan_id=loan_id)
        except Loan.DoesNotExist:
            return Response({'error': 'Loan not found'}, status=404)
        customer = loan.customer
        return Response({
            'loan_id': loan.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age
            },
            'loan_amount': loan.loan_amount,
            'interest_rate': loan.interest_rate,
            'loan_approved': True,
            'monthly_installment': round(loan.monthly_repayment, 2),
            'tenure': loan.tenure
        })

class ViewLoansByCustomerView(APIView):
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=404)
        loans = Loan.objects.filter(customer=customer)
        loan_list = []
        for loan in loans:
            repayments_left = loan.tenure  # You can adjust this if you track EMIs paid
            loan_list.append({
                'loan_id': loan.loan_id,
                'loan_amount': loan.loan_amount,
                'loan_approved': True,
                'interest_rate': loan.interest_rate,
                'monthly_installment': round(loan.monthly_repayment, 2),
                'repayments_left': repayments_left
            })
        return Response(loan_list)
