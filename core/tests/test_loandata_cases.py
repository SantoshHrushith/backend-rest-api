from django.urls import reverse
from rest_framework.test import APITestCase
from core.models import Customer, Loan
from datetime import date

class TestLoanDataImportAndEligibility(APITestCase):
    def setUp(self):
        # Add a few customers from your sample data
        self.customer_14 = Customer.objects.create(
            customer_id=14, first_name="Adaline", last_name="Diaz", age=65, phone_number="9519253076",
            monthly_salary=253000, approved_limit=3900000, current_debt=0
        )
        self.customer_270 = Customer.objects.create(
            customer_id=270, first_name="", last_name="", age=0, phone_number="", monthly_salary=0, approved_limit=0, current_debt=0
        )
        self.customer_28 = Customer.objects.create(
            customer_id=28, first_name="", last_name="", age=0, phone_number="", monthly_salary=0, approved_limit=0, current_debt=0
        )
        # ...add more as needed

    def test_create_loan_for_customer_14(self):
        url = reverse('create-loan')
        data = {
            "customer_id": 14,
            "loan_amount": 900000,
            "interest_rate": 8.2,
            "tenure": 129
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['loan_approved'])
        self.assertEqual(response.data['customer_id'], 14)
        self.assertIn('monthly_installment', response.data)

    def test_create_loan_for_customer_270(self):
        url = reverse('create-loan')
        data = {
            "customer_id": 270,
            "loan_amount": 300000,
            "interest_rate": 13.46,
            "tenure": 3
        }
        response = self.client.post(url, data, format='json')
        # This customer has no salary/limit, so likely not approved
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['loan_approved'])
        self.assertEqual(response.data['customer_id'], 270)
        self.assertIn('monthly_installment', response.data)

    def test_create_loan_for_customer_28(self):
        url = reverse('create-loan')
        data = {
            "customer_id": 28,
            "loan_amount": 200000,
            "interest_rate": 12.39,
            "tenure": 147
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['loan_approved'])
        self.assertEqual(response.data['customer_id'], 28)
        self.assertIn('monthly_installment', response.data)

    def test_check_eligibility_for_customer_14(self):
        url = reverse('check-eligibility')
        data = {
            "customer_id": 14,
            "loan_amount": 900000,
            "interest_rate": 8.2,
            "tenure": 129
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('approval', response.data)
        self.assertTrue(response.data['approval'])
        self.assertIn('monthly_installment', response.data)

    def test_check_eligibility_for_customer_270(self):
        url = reverse('check-eligibility')
        data = {
            "customer_id": 270,
            "loan_amount": 300000,
            "interest_rate": 13.46,
            "tenure": 3
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn('approval', response.data)
        self.assertFalse(response.data['approval'])
        self.assertIn('monthly_installment', response.data)
