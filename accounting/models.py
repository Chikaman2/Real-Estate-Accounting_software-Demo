from django.db import models

# Create your models here.
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model
from decimal import Decimal

User = get_user_model()


# ==========================================
# 1. Configuration & Setup
# ==========================================

class AccountType(models.TextChoices):
    # Standard 5 Accounting Categories
    ASSET = 'ASSET', _('Asset')
    LIABILITY = 'LIABILITY', _('Liability')
    EQUITY = 'EQUITY', _('Equity')
    INCOME = 'INCOME', _('Income')
    EXPENSE = 'EXPENSE', _('Expense')


class AccountSubType(models.TextChoices):
    # Granular detail for Financial Statements
    CURRENT_ASSET = 'CURRENT_ASSET', _('Current Asset')  # Cash, Bank, AR
    NON_CURRENT_ASSET = 'NON_CURRENT_ASSET', _('Non-Current Asset')  # Land, Equipment
    CURRENT_LIABILITY = 'CURRENT_LIABILITY', _('Current Liability')  # AP, Taxes
    NON_CURRENT_LIABILITY = 'NON_CURRENT_LIABILITY', _('Long Term Liability')
    EQUITY = 'EQUITY', _('Equity')
    OPERATING_INCOME = 'OPERATING_INCOME', _('Operating Income')  # Land Sales
    DIRECT_COST = 'DIRECT_COST', _('Direct Cost (COGS)')  # Cost of Land Sold
    EXPENSE = 'EXPENSE', _('Operating Expense')  # Salaries, Rent


class FiscalYear(models.Model):
    name = models.CharField(max_length=50, help_text="e.g., 2025 Financial Year")
    start_date = models.DateField()
    end_date = models.DateField()
    is_closed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.name


# ==========================================
# 2. Chart of Accounts
# ==========================================

class Account(models.Model):
    code = models.CharField(max_length=20, unique=True, help_text="e.g., 1000, 4000")
    name = models.CharField(max_length=255)
    account_type = models.CharField(max_length=20, choices=AccountType.choices)
    sub_type = models.CharField(max_length=30, choices=AccountSubType.choices)

    # Hierarchy
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children')

    # Configuration
    is_active = models.BooleanField(default=True)
    is_reconcilable = models.BooleanField(default=False, help_text="Used for Bank Accounts or Clearing Accounts")

    # Context specific to Real Estate/Nigeria
    currency = models.CharField(max_length=3, default='NGN')
    note = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"


# ==========================================
# 3. Double Entry Engine (The Core)
# ==========================================

class JournalEntry(models.Model):
    """
    Represents a single transaction (e.g., An Invoice, A Payment, A Journal Voucher).
    Must always have at least 2 JournalItems (Debits = Credits).
    """
    date = models.DateField()
    description = models.CharField(max_length=255)
    reference = models.CharField(max_length=100, blank=True, help_text="Invoice #, Receipt #, Check #")

    posted_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_posted = models.BooleanField(default=False, help_text="Draft vs Finalized")

    class Meta:
        verbose_name_plural = "Journal Entries"
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.date} - {self.description} ({self.reference})"

    @property
    def total_debit(self):
        return self.items.aggregate(total=models.Sum('debit'))['total'] or Decimal('0.00')

    @property
    def total_credit(self):
        return self.items.aggregate(total=models.Sum('credit'))['total'] or Decimal('0.00')

    def clean(self):
        # Strict Accounting Check
        if self.is_posted:
            if self.total_debit != self.total_credit:
                raise ValidationError(
                    _(f"Trial Balance Error: Debits (₦{self.total_debit}) do not equal Credits (₦{self.total_credit})."))


class JournalItem(models.Model):
    """
    A single line in a Journal Entry.
    """
    entry = models.ForeignKey(JournalEntry, related_name='items', on_delete=models.CASCADE)
    account = models.ForeignKey(Account, on_delete=models.PROTECT)

    # Financials
    debit = models.DecimalField(max_digits=20, decimal_places=2, default=0.00)
    credit = models.DecimalField(max_digits=20, decimal_places=2, default=0.00)

    # Real Estate & CRM Linkage
    # Note: Create these models in their respective apps (crm, properties)
    # and link them here. Using generic strings or nullable FKs is fine.
    # customer = models.ForeignKey('crm.Customer', null=True, blank=True, on_delete=models.SET_NULL)
    # property = models.ForeignKey('properties.Property', null=True, blank=True, on_delete=models.SET_NULL)

    memo = models.CharField(max_length=255, blank=True, help_text="Line item explanation")

    def clean(self):
        if self.debit > 0 and self.credit > 0:
            raise ValidationError("A single line item cannot be both a Debit and a Credit.")
        if self.debit < 0 or self.credit < 0:
            raise ValidationError("Debits and Credits cannot be negative.")

    def __str__(self):
        return f"{self.account.code} | Dr: {self.debit} | Cr: {self.credit}"