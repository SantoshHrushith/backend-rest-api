from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import Customer, Loan
from datetime import date

class TestRegisterView(APITestCase):
    def test_register_customer(self):
        url = reverse('register')
        data = {
            "first_name": "Alice",
            "last_name": "Smith",
            "phone_number": "9876543210",
            "age": 28,
            "monthly_income": 50000
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('customer_id', response.data)
        self.assertIn('name', response.data)
        self.assertEqual(response.data['name'], f"{data['first_name']} {data['last_name']}")
        self.assertEqual(response.data['age'], data['age'])
        self.assertEqual(response.data['monthly_income'], data['monthly_income'])
        self.assertIn('approved_limit', response.data)

class TestCheckEligibilityView(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Bob",
            last_name="Brown",
            phone_number="5555555555",
            age=35,
            monthly_salary=80000,
            approved_limit=2000000,
            current_debt=0
        )
        self.url = reverse('check-eligibility')

    def test_check_eligibility(self):
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 100000,
            "interest_rate": 10.0,
            "tenure": 12
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('approval', response.data)
        self.assertIn('monthly_installment', response.data)

class TestViewLoanView(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Carol",
            last_name="White",
            phone_number="2223334444",
            age=40,
            monthly_salary=120000,
            approved_limit=3000000,
            current_debt=0
        )
        self.loan = Loan.objects.create(
            customer=self.customer,
            loan_amount=200000,
            tenure=24,
            interest_rate=9.5,
            monthly_repayment=9000,
            emis_paid_on_time=24,
            start_date=date.today(),
            end_date=date.today()
        )
        self.url = reverse('view-loan', args=[self.loan.loan_id])

    def test_view_loan(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['loan_id'], self.loan.loan_id)
        self.assertEqual(response.data['customer']['id'], self.customer.customer_id)
        self.assertIn('monthly_installment', response.data)

class TestViewLoansByCustomerView(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Dan",
            last_name="Green",
            phone_number="1112223333",
            age=32,
            monthly_salary=90000,
            approved_limit=2500000,
            current_debt=0
        )
        self.loan1 = Loan.objects.create(
            customer=self.customer,
            loan_amount=150000,
            tenure=12,
            interest_rate=10.0,
            monthly_repayment=13000,
            emis_paid_on_time=12,
            start_date=date.today(),
            end_date=date.today()
        )
        self.loan2 = Loan.objects.create(
            customer=self.customer,
            loan_amount=100000,
            tenure=6,
            interest_rate=11.0,
            monthly_repayment=9000,
            emis_paid_on_time=6,
            start_date=date.today(),
            end_date=date.today()
        )
        self.url = reverse('view-loans', args=[self.customer.customer_id])

    def test_view_loans_by_customer(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        loan_ids = [loan['loan_id'] for loan in response.data]
        self.assertIn(self.loan1.loan_id, loan_ids)
        self.assertIn(self.loan2.loan_id, loan_ids)
