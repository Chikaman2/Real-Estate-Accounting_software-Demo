from django.db import transaction
from django.core.exceptions import ValidationError
from decimal import Decimal

# --- IMPORT YOUR MODELS HERE ---
from .models import JournalEntry, JournalItem, Account


# -------------------------------

def post_land_sale_transaction(sale_data, user):
    """
    Service function to handle the accounting side of a Land Sale.
    """

    # 1. Parse Data safely
    # We use Decimal() to ensure currency precision
    sale_amount = Decimal(str(sale_data.get('sale_amount', 0)))
    doc_fee = Decimal(str(sale_data.get('doc_fee', 0)))
    amount_paid = Decimal(str(sale_data.get('amount_paid', 0)))

    # 2. Logic
    vat_amount = doc_fee * Decimal('0.075')  # 7.5% VAT
    total_receivable = sale_amount + doc_fee + vat_amount
    remaining_balance = total_receivable - amount_paid

    # 3. Validation
    if amount_paid > total_receivable:
        raise ValidationError("Amount paid cannot exceed total invoice value.")

    # 4. Database Transaction
    with transaction.atomic():
        # Create Head Entry
        entry = JournalEntry.objects.create(
            date=sale_data.get('date'),
            description=sale_data.get('description'),
            reference=sale_data.get('invoice_number'),
            posted_by=user,
            is_posted=True
        )

        # --- CREDITS (Income & Liabilities) ---

        # Cr Land Sales Revenue (Code 4000)
        JournalItem.objects.create(
            entry=entry,
            account=Account.objects.get(code='4000'),
            credit=sale_amount
        )

        # Cr Documentation Income (Code 4200)
        if doc_fee > 0:
            JournalItem.objects.create(
                entry=entry,
                account=Account.objects.get(code='4200'),
                credit=doc_fee
            )

        # Cr VAT Payable (Code 2100)
        if vat_amount > 0:
            JournalItem.objects.create(
                entry=entry,
                account=Account.objects.get(code='2100'),
                credit=vat_amount
            )

        # --- DEBITS (Assets) ---

        # Dr Bank (Code 1010)
        if amount_paid > 0:
            JournalItem.objects.create(
                entry=entry,
                account=Account.objects.get(code='1010'),
                debit=amount_paid
            )

        # Dr Accounts Receivable (Code 1200)
        if remaining_balance > 0:
            JournalItem.objects.create(
                entry=entry,
                account=Account.objects.get(code='1200'),
                debit=remaining_balance,
                memo=f"Balance due for {sale_data.get('invoice_number')}"
            )

    return entry