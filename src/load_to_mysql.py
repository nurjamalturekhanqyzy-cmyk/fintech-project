import json
import mysql.connector
from config import mysql_config

# ============================================================
# MYSQL-ГЕ ЖҮКТЕУ (ТҮЗЕТІЛГЕН НҰСҚА)
# ============================================================

def load_to_mysql():
    """JSON деректерін MySQL-ге жүктеу"""
    
    print("=" * 60)
    print("MYSQL-ГЕ ЖҮКТЕУ")
    print("=" * 60)
    
    try:
        # JSON деректерін жүктеу
        with open('data/users.json', 'r', encoding='utf-8') as f:
            users = json.load(f)
        
        with open('data/products.json', 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        with open('data/applications.json', 'r', encoding='utf-8') as f:
            applications = json.load(f)
        
        with open('data/transaction_logs.json', 'r', encoding='utf-8') as f:
            transaction_logs = json.load(f)
        
        # MySQL-ге қосылу
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        # 1. Пайдаланушыларды енгізу
        for user in users:
            cursor.execute("""
                INSERT INTO Users (id, full_name, birth_date, registration_date, email, phone, region)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                full_name = VALUES(full_name),
                birth_date = VALUES(birth_date),
                email = VALUES(email),
                phone = VALUES(phone)
            """, (
                user['user_id'],
                user['full_name'],
                user['birth_date'],
                user['registration_date'],
                user['email'],
                user['phone'],
                user.get('region', 'Unknown')
            ))
        
        # 2. Кредиттік өнімдерді енгізу
        for product in products:
            cursor.execute("""
                INSERT INTO CreditProducts (id, product_name, category, min_amount, max_amount, interest_rate, term_months)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                product_name = VALUES(product_name),
                category = VALUES(category),
                min_amount = VALUES(min_amount),
                max_amount = VALUES(max_amount),
                interest_rate = VALUES(interest_rate),
                term_months = VALUES(term_months)
            """, (
                product['product_id'],
                product['product_name'],
                product.get('category', 'General'),
                product['min_amount'],
                product['max_amount'],
                product['interest_rate'],
                product['term_months']
            ))
        
        # 3. Өтінімдерді енгізу
        for app in applications:
            cursor.execute("""
                INSERT INTO Applications (
                    id, user_id, product_id, requested_amount,
                    status, application_date, approved_amount, credit_limit
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                status = VALUES(status),
                approved_amount = VALUES(approved_amount),
                credit_limit = VALUES(credit_limit)
            """, (
                app['application_id'],
                app['user_id'],
                app['product_id'],
                app['requested_amount'],
                app['status'],
                app['created_date'],
                app.get('approved_amount', None),
                app.get('credit_limit', None)
            ))
        
        # 4. Транзакция журналын енгізу
        for log in transaction_logs:
            cursor.execute("""
                INSERT INTO TransactionLogs (
                    id, application_id, amount, transaction_type, description
                ) VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                amount = VALUES(amount),
                transaction_type = VALUES(transaction_type)
            """, (
                log['log_id'],
                log['application_id'],
                log['amount'],
                log['transaction_type'],
                log.get('description', '')
            ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("=" * 60)
        print("MYSQL-ГЕ ЖҮКТЕУ АЯҚТАЛДЫ!")
        print("=" * 60)
        print(f"Пайдаланушылар: {len(users)}")
        print(f"Кредиттік өнімдер: {len(products)}")
        print(f"Өтінімдер: {len(applications)}")
        print(f"Транзакциялар: {len(transaction_logs)}")
        print("=" * 60)
        
    except FileNotFoundError as e:
        print(f"❌ Файл табылмады: {e}")
        print("Алдымен 'python src/generate_data.py' іске қосыңыз")
    except Exception as e:
        print(f"❌ Қате: {e}")

if __name__ == '__main__':
    load_to_mysql()