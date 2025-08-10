from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import Customer, Loan
from datetime import date

class CreateLoanViewTests(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="John",
            last_name="Doe",
            phone_number="1234567890",
            age=30,
            monthly_salary=100000,
            approved_limit=3000000,
            current_debt=0
        )
        self.url = reverse('create-loan')

    def test_loan_approved(self):
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 100000,
            "interest_rate": 10.0,
            "tenure": 12
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['loan_approved'])
        self.assertIsNotNone(response.data['loan_id'])
        self.assertEqual(response.data['customer_id'], self.customer.customer_id)
        self.assertIn('monthly_installment', response.data)
        self.assertEqual(Loan.objects.count(), 1)
        loan = Loan.objects.first()
        self.assertEqual(loan.start_date, date.today())

    def test_loan_not_approved(self):
        # Set up customer with low approved_limit and salary to guarantee rejection
        self.customer.current_debt = 10000000
        self.customer.approved_limit = 0
        self.customer.monthly_salary = 0
        self.customer.save()
        data = {
            "customer_id": self.customer.customer_id,
            "loan_amount": 100000,
            "interest_rate": 10.0,
            "tenure": 12
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['loan_approved'])
        self.assertIsNone(response.data['loan_id'])
        self.assertEqual(response.data['customer_id'], self.customer.customer_id)
        self.assertIn('monthly_installment', response.data)
        self.assertEqual(Loan.objects.count(), 0)
