import mysql.connector
from config import mysql_config

# ============================================================
# САҚТАЛҒАН ПРОЦЕДУРАМЕН ЖҰМЫС (ТҮЗЕТІЛГЕН)
# ============================================================

def get_mysql_connection():
    """MySQL-ге қосылу"""
    return mysql.connector.connect(**mysql_config)

def approve_application(application_id, user_age):
    """sp_ApproveApplication процедурасын шақыру"""
    
    conn = get_mysql_connection()
    cursor = conn.cursor()
    
    try:
        # 3-параметр: OUT параметрі
        cursor.callproc('sp_ApproveApplication', (application_id, user_age, None))
        conn.commit()
        
        # OUT параметрінің нәтижесін алу
        for result in cursor.stored_results():
            row = result.fetchone()
            if row:
                print(f"📝 Нәтиже: {row[0]}")
        
        print(f"✅ {application_id} өтінімі өңделді!")
        return True
    except mysql.connector.Error as e:
        print(f"❌ Қате: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def get_application_status(application_id):
    """Өтінім мәртебесін алу"""
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, status, credit_limit, approved_amount
        FROM Applications
        WHERE id = %s
    """, (application_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def test_procedure():
    """Процедураны тексеру"""
    print("=" * 60)
    print("ПРОЦЕДУРАНЫ ТЕКСЕРУ")
    print("=" * 60)
    
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT a.id, a.user_id,
               TIMESTAMPDIFF(YEAR, u.birth_date, CURDATE()) AS user_age
        FROM Applications a
        JOIN Users u ON a.user_id = u.id
        WHERE a.status = 'pending'
        LIMIT 1
    """)
    
    pending_app = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if pending_app:
        app_id = pending_app['id']
        user_age = pending_app['user_age']
        print(f"📋 Өтінім ID: {app_id}")
        print(f"👤 Пайдаланушы жасы: {user_age}")
        approve_application(app_id, user_age)
        status = get_application_status(app_id)
        print(f"\n📊 Өтінім туралы:")
        print(f"  Мәртебе: {status['status']}")
        
        # None мәнін тексеру
        if status['credit_limit']:
            print(f"  Кредиттік лимит: {status['credit_limit']:,.0f} ₸")
        else:
            print("  Кредиттік лимит: Жоқ")
            
        if status['approved_amount']:
            print(f"  Мақұлданған сома: {status['approved_amount']:,.0f} ₸")
        else:
            print("  Мақұлданған сома: Жоқ")
    else:
        print("❌ Күтудегі өтінімдер жоқ!")

def manual_approve():
    """Қолмен мақұлдау"""
    
    print("=" * 60)
    print("ҚОЛМЕН МАҚҰЛДАУ")
    print("=" * 60)
    
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT 
            a.id,
            u.full_name,
            TIMESTAMPDIFF(YEAR, u.birth_date, CURDATE()) AS age,
            a.requested_amount,
            a.application_date
        FROM Applications a
        JOIN Users u ON a.user_id = u.id
        WHERE a.status = 'pending'
    """)
    
    pending_apps = cursor.fetchall()
    cursor.close()
    conn.close()
    
    if not pending_apps:
        print("❌ Күтудегі өтінімдер жоқ!")
        return
    
    print("\n📋 Күтудегі өтінімдер:")
    for app in pending_apps:
        print(f"  ID: {app['id']} | {app['full_name']} | "
              f"Жасы: {app['age']} | Сома: {app['requested_amount']:,.0f} ₸")
    
    try:
        app_id = int(input("\nМақұлдау үшін өтінім ID-ін енгізіңіз: "))
        user_age = int(input("Пайдаланушы жасын енгізіңіз: "))
        
        approve_application(app_id, user_age)
        
        status = get_application_status(app_id)
        print(f"\n✅ Өтінім мақұлданды!")
        if status['credit_limit']:
            print(f"  Кредиттік лимит: {status['credit_limit']:,.0f} ₸")
        else:
            print("  Кредиттік лимит: Жоқ")
    except ValueError:
        print("❌ Жарамсыз мән!")

if __name__ == '__main__':
    test_procedure()