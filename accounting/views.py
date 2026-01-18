from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, CreateAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Sum
from django.contrib.auth.models import User

# Import your models and serializers
from .models import Account, JournalEntry
from .serializers import (
    AccountSerializer,
    JournalEntrySerializer,
    LandSaleSerializer,
    UserSerializer
)
from .services import post_land_sale_transaction


# ==========================================
# 1. AUTHENTICATION VIEWS
# ==========================================

class RegisterView(CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]  # Allow anyone to register
    serializer_class = UserSerializer


# ==========================================
# 2. ACCOUNTING VIEWS
# ==========================================

# Endpoint to list all Accounts (for Dropdowns in React)
class AccountListView(ListAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]


# Endpoint to Post a Land Sale
class PostLandSaleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Validate input data using the Serializer
        serializer = LandSaleSerializer(data=request.data)
        if serializer.is_valid():
            try:
                # Call the Business Logic Service
                entry = post_land_sale_transaction(
                    sale_data=serializer.validated_data,
                    user=request.user
                )
                return Response(
                    {"message": "Sale posted successfully", "journal_id": entry.id},
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Endpoint to view the General Ledger (Journal Entries)
class JournalEntryListView(ListAPIView):
    queryset = JournalEntry.objects.all()
    serializer_class = JournalEntrySerializer
    permission_classes = [IsAuthenticated]


# Endpoint for Trial Balance (The Financial Report)
class TrialBalanceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Aggregate all debits and credits for each account
        accounts = Account.objects.all()
        report = []

        total_debit_sum = 0
        total_credit_sum = 0

        for acc in accounts:
            # Sum up all journal items linked to this account
            debit = acc.journalitem_set.aggregate(Sum('debit'))['debit__sum'] or 0
            credit = acc.journalitem_set.aggregate(Sum('credit'))['credit__sum'] or 0

            # Net Balance logic
            balance = debit - credit

            if balance != 0:  # Only show active accounts
                report.append({
                    "account_code": acc.code,
                    "account_name": acc.name,
                    "debit": balance if balance > 0 else 0,
                    "credit": abs(balance) if balance < 0 else 0
                })
                if balance > 0:
                    total_debit_sum += balance
                else:
                    total_credit_sum += abs(balance)

        return Response({
            "report": report,
            "total_debit": total_debit_sum,
            "total_credit": total_credit_sum
        })