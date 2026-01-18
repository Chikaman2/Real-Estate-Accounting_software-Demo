from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Account, JournalEntry, JournalItem

# ==========================================
# 1. AUTH SERIALIZERS (Registration)
# ==========================================

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'email']

    def create(self, validated_data):
        # Securely create user with hashed password
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', '')
        )
        return user

# ==========================================
# 2. ACCOUNTING SERIALIZERS
# ==========================================

class AccountSerializer(serializers.ModelSerializer):
    """
    Used to list accounts in dropdowns (e.g. selecting 'UBA Bank' or 'Land Sales')
    """
    class Meta:
        model = Account
        fields = ['id', 'code', 'name', 'account_type', 'sub_type']

class JournalItemSerializer(serializers.ModelSerializer):
    """
    Shows the details of a single line (Debit/Credit) inside an entry.
    """
    account_name = serializers.CharField(source='account.name', read_only=True)

    class Meta:
        model = JournalItem
        fields = ['id', 'account', 'account_name', 'debit', 'credit', 'memo']

class JournalEntrySerializer(serializers.ModelSerializer):
    """
    Shows the full Journal Entry with all its items (Debits and Credits).
    """
    items = JournalItemSerializer(many=True, read_only=True)
    posted_by_name = serializers.CharField(source='posted_by.username', read_only=True)

    class Meta:
        model = JournalEntry
        fields = ['id', 'date', 'description', 'reference', 'total_debit', 'total_credit', 'is_posted', 'posted_by_name', 'items']

# --- Specialized Serializer for the Land Sale Action ---
class LandSaleSerializer(serializers.Serializer):
    """
    Validates data coming from the React Frontend for a Land Sale.
    This doesn't link directly to a model; it just checks if the inputs are correct.
    """
    date = serializers.DateField()
    description = serializers.CharField()
    invoice_number = serializers.CharField()
    sale_amount = serializers.DecimalField(max_digits=20, decimal_places=2)
    doc_fee = serializers.DecimalField(max_digits=20, decimal_places=2, required=False, default=0)
    amount_paid = serializers.DecimalField(max_digits=20, decimal_places=2, required=False, default=0)
    customer_name = serializers.CharField(required=False)
    plot_number = serializers.CharField(required=False)


