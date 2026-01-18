# management/commands/seed_coa.py
from django.core.management.base import BaseCommand
from accounting.models import Account, AccountType, AccountSubType


class Command(BaseCommand):
    help = 'Seeds the database with a Nigerian Real Estate Chart of Accounts'

    def handle(self, *args, **kwargs):
        accounts = [
            # --- ASSETS (1000-1999) ---
            # Current Assets
            {"code": "1000", "name": "Cash on Hand", "type": AccountType.ASSET, "sub": AccountSubType.CURRENT_ASSET},
            {"code": "1010", "name": "UBA Bank - Main", "type": AccountType.ASSET, "sub": AccountSubType.CURRENT_ASSET},
            {"code": "1020", "name": "Zenith Bank - Collection", "type": AccountType.ASSET,
             "sub": AccountSubType.CURRENT_ASSET},
            {"code": "1200", "name": "Accounts Receivable (Debtors)", "type": AccountType.ASSET,
             "sub": AccountSubType.CURRENT_ASSET},
            {"code": "1300", "name": "Staff Loans/Advances", "type": AccountType.ASSET,
             "sub": AccountSubType.CURRENT_ASSET},
            # Inventory (Crucial for Real Estate)
            {"code": "1400", "name": "Inventory - Land (Available for Sale)", "type": AccountType.ASSET,
             "sub": AccountSubType.CURRENT_ASSET},
            {"code": "1410", "name": "Work in Progress (Construction)", "type": AccountType.ASSET,
             "sub": AccountSubType.CURRENT_ASSET},

            # Non-Current Assets
            {"code": "1500", "name": "Office Equipment", "type": AccountType.ASSET,
             "sub": AccountSubType.NON_CURRENT_ASSET},
            {"code": "1600", "name": "Motor Vehicles", "type": AccountType.ASSET,
             "sub": AccountSubType.NON_CURRENT_ASSET},

            # --- LIABILITIES (2000-2999) ---
            {"code": "2000", "name": "Accounts Payable (Creditors)", "type": AccountType.LIABILITY,
             "sub": AccountSubType.CURRENT_LIABILITY},
            {"code": "2100", "name": "VAT Payable (7.5%)", "type": AccountType.LIABILITY,
             "sub": AccountSubType.CURRENT_LIABILITY},
            {"code": "2110", "name": "WHT Payable (5% / 10%)", "type": AccountType.LIABILITY,
             "sub": AccountSubType.CURRENT_LIABILITY},
            {"code": "2200", "name": "Commissions Payable (Agents)", "type": AccountType.LIABILITY,
             "sub": AccountSubType.CURRENT_LIABILITY},
            {"code": "2300", "name": "Deferred Revenue (Unearned Land Income)", "type": AccountType.LIABILITY,
             "sub": AccountSubType.CURRENT_LIABILITY},

            # --- EQUITY (3000-3999) ---
            {"code": "3000", "name": "Owner's Capital", "type": AccountType.EQUITY, "sub": AccountSubType.EQUITY},
            {"code": "3100", "name": "Retained Earnings", "type": AccountType.EQUITY, "sub": AccountSubType.EQUITY},

            # --- INCOME (4000-4999) ---
            {"code": "4000", "name": "Sales of Land", "type": AccountType.INCOME,
             "sub": AccountSubType.OPERATING_INCOME},
            {"code": "4010", "name": "Sales of Buildings", "type": AccountType.INCOME,
             "sub": AccountSubType.OPERATING_INCOME},
            {"code": "4100", "name": "Survey Fees Income", "type": AccountType.INCOME,
             "sub": AccountSubType.OPERATING_INCOME},
            {"code": "4200", "name": "Legal/Deed Documentation Income", "type": AccountType.INCOME,
             "sub": AccountSubType.OPERATING_INCOME},
            {"code": "4300", "name": "Development Levy Income", "type": AccountType.INCOME,
             "sub": AccountSubType.OPERATING_INCOME},

            # --- EXPENSES (5000-6999) ---
            # Cost of Sales
            {"code": "5000", "name": "Cost of Land Sold", "type": AccountType.EXPENSE,
             "sub": AccountSubType.DIRECT_COST},
            {"code": "5100", "name": "Surveying Expenses (Site)", "type": AccountType.EXPENSE,
             "sub": AccountSubType.DIRECT_COST},
            {"code": "5200", "name": "Sales Commissions Expense", "type": AccountType.EXPENSE,
             "sub": AccountSubType.DIRECT_COST},

            # Operating Expenses
            {"code": "6000", "name": "Office Rent", "type": AccountType.EXPENSE, "sub": AccountSubType.EXPENSE},
            {"code": "6010", "name": "Salaries & Wages", "type": AccountType.EXPENSE, "sub": AccountSubType.EXPENSE},
            {"code": "6020", "name": "Marketing & Advertising", "type": AccountType.EXPENSE,
             "sub": AccountSubType.EXPENSE},
            {"code": "6030", "name": "Fuel & Diesel", "type": AccountType.EXPENSE, "sub": AccountSubType.EXPENSE},
            {"code": "6040", "name": "Bank Charges", "type": AccountType.EXPENSE, "sub": AccountSubType.EXPENSE},
        ]

        for acc in accounts:
            Account.objects.get_or_create(code=acc['code'], defaults=acc)

        self.stdout.write(self.style.SUCCESS('Successfully seeded Chart of Accounts'))