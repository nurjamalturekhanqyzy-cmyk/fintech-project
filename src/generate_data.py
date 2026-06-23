import json
import random
import os
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('ru_RU')

# ============================================================
# ДЕРЕКТЕР ГЕНЕРАЦИЯЛАУ
# ============================================================

def generate_users(count=30):
    """Пайдаланушылар генерациялау"""
    users = []
    for i in range(1, count + 1):
        birth_date = fake.date_between(start_date='-60y', end_date='-18y')
        users.append({
            'user_id': i,
            'full_name': fake.name(),
            'birth_date': birth_date.isoformat(),
            'registration_date': fake.date_between(start_date='-365d', end_date='today').isoformat(),
            'email': fake.email(),
            'phone': fake.phone_number()
        })
    return users

def generate_products():
    """Кредиттік өнімдер генерациялау"""
    product_names = ['Standard Credit', 'Premium Credit', 'Business Credit', 'Student Credit']
    products = []
    for i, name in enumerate(product_names, 1):
        products.append({
            'product_id': i,
            'product_name': name,
            'min_amount': random.randint(50000, 500000),
            'max_amount': random.randint(1000000, 10000000),
            'interest_rate': round(random.uniform(5, 25), 2),
            'term_months': random.choice([6, 12, 24, 36, 60])
        })
    return products

def generate_applications(users, products, count=50):
    """Өтінімдер генерациялау"""
    applications = []
    statuses = ['pending', 'approved', 'rejected']
    
    for i in range(1, count + 1):
        user = random.choice(users)
        product = random.choice(products)
        
        app = {
            'application_id': i,
            'user_id': user['user_id'],
            'product_id': product['product_id'],
            'requested_amount': round(random.uniform(100000, 5000000), 2),
            'status': random.choice(statuses),
            'created_date': fake.date_between(start_date='-30d', end_date='today').isoformat(),
            'approved_date': None,
            'credit_limit': None
        }
        
        if app['status'] == 'approved':
            app['approved_date'] = fake.date_between(start_date='-10d', end_date='today').isoformat()
            app['credit_limit'] = round(random.uniform(500000, 3000000), 2)
        
        applications.append(app)
    
    return applications

def generate_transaction_logs(applications):
    """Транзакция журналын генерациялау"""
    logs = []
    log_id = 1
    
    for app in applications:
        if app['status'] == 'approved':
            logs.append({
                'log_id': log_id,
                'application_id': app['application_id'],
                'transaction_type': 'credit_approval',
                'amount': app['requested_amount'],
                'commission': round(app['requested_amount'] * 0.02, 2),
                'log_date': app['approved_date']
            })
            log_id += 1
    
    return logs

def generate_scoring_data(applications):
    """Скоринг деректерін генерациялау (MongoDB үшін)"""
    scoring_data = []
    
    for app in applications:
        if app['status'] == 'approved':
            scoring_data.append({
                'application_id': f"app_{app['application_id']:04d}",
                'user_id': app['user_id'],
                'scoring_results': {
                    'bki_history': {
                        'score_value': random.randint(300, 850),
                        'active_debts_count': random.randint(0, 5)
                    },
                    'antifraud_flags': {
                        'device_match': random.choice([True, False]),
                        'ip_risk_level': random.choice(['low', 'medium', 'high'])
                    }
                },
                'created_at': datetime.now().isoformat()
            })
    
    return scoring_data

# ============================================================
# НЕГІЗГІ ПРОЦЕСС
# ============================================================

print("=" * 60)
print("1-НҰСҚА: FinTech - ДЕРЕКТЕР ГЕНЕРАЦИЯЛАУ")
print("=" * 60)

# Деректер генерациялау
users = generate_users(30)
products = generate_products()
applications = generate_applications(users, products, 50)
transaction_logs = generate_transaction_logs(applications)
scoring_data = generate_scoring_data(applications)

# data/ папкасын жасау
os.makedirs('data', exist_ok=True)

# JSON файлдарға сақтау
with open('data/users.json', 'w', encoding='utf-8') as f:
    json.dump(users, f, ensure_ascii=False, indent=2)

with open('data/products.json', 'w', encoding='utf-8') as f:
    json.dump(products, f, ensure_ascii=False, indent=2)

with open('data/applications.json', 'w', encoding='utf-8') as f:
    json.dump(applications, f, ensure_ascii=False, indent=2)

with open('data/transaction_logs.json', 'w', encoding='utf-8') as f:
    json.dump(transaction_logs, f, ensure_ascii=False, indent=2)

with open('data/scoring_data.json', 'w', encoding='utf-8') as f:
    json.dump(scoring_data, f, ensure_ascii=False, indent=2)

print("=" * 60)
print("ДЕРЕКТЕР ГЕНЕРАЦИЯЛАНДЫ!")
print("=" * 60)
print(f"Пайдаланушылар: {len(users)}")
print(f"Кредиттік өнімдер: {len(products)}")
print(f"Өтінімдер: {len(applications)}")
print(f"Транзакциялар: {len(transaction_logs)}")
print(f"Скоринг деректері: {len(scoring_data)}")
print("=" * 60)
print("data/ папкасына сақталды!")
print("=" * 60)