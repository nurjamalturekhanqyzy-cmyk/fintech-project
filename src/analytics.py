import mysql.connector
import pandas as pd
from config import mysql_config

def get_mysql_connection():
    return mysql.connector.connect(**mysql_config)

def run_analytics():
    conn = get_mysql_connection()
    
    print("=" * 80)
    print("FIN TECH - АНАЛИТИКА")
    print("=" * 80)
    
    # 1. Өтінім статистикасы
    print("\n📊 1. Өтінім статистикасы:")
    print("-" * 60)
    query1 = """
    SELECT status, COUNT(*) AS count,
           ROUND(AVG(requested_amount), 0) AS avg_amount
    FROM Applications
    GROUP BY status
    ORDER BY count DESC
    """
    df1 = pd.read_sql(query1, conn)
    print(df1.to_string(index=False))
    
    # 2. Танымал кредиттік өнімдер
    print("\n🏷️ 2. Танымал кредиттік өнімдер:")
    print("-" * 60)
    query2 = """
    SELECT cp.product_name, COUNT(*) AS applications_count,
           ROUND(AVG(a.requested_amount), 0) AS avg_amount
    FROM Applications a
    JOIN CreditProducts cp ON a.product_id = cp.id
    GROUP BY cp.product_name
    ORDER BY applications_count DESC
    """
    df2 = pd.read_sql(query2, conn)
    print(df2.to_string(index=False))
    
    # 3. Күн бойынша өтінімдер
    print("\n📅 3. Күн бойынша өтінімдер (соңғы 10 күн):")
    print("-" * 60)
    query3 = """
    SELECT DATE(application_date) AS date, COUNT(*) AS count
    FROM Applications
    GROUP BY DATE(application_date)
    ORDER BY date DESC
    LIMIT 10
    """
    df3 = pd.read_sql(query3, conn)
    print(df3.to_string(index=False))
    
    # 4. Ең белсенді пайдаланушылар
    print("\n👤 4. Ең белсенді пайдаланушылар:")
    print("-" * 60)
    query4 = """
    SELECT u.full_name, COUNT(*) AS application_count,
           ROUND(SUM(a.requested_amount), 0) AS total_amount
    FROM Applications a
    JOIN Users u ON a.user_id = u.id
    GROUP BY u.id, u.full_name
    ORDER BY application_count DESC
    LIMIT 5
    """
    df4 = pd.read_sql(query4, conn)
    print(df4.to_string(index=False))
    
    # 5. Орташадан жоғары өнімдер
    print("\n⭐ 5. Орташадан жоғары өнімдер:")
    print("-" * 60)
    query5 = """
    SELECT cp.product_name,
           ROUND(AVG(a.requested_amount), 0) AS avg_amount,
           ROUND(SUM(a.requested_amount), 0) AS total_amount
    FROM Applications a
    JOIN CreditProducts cp ON a.product_id = cp.id
    GROUP BY cp.product_name
    HAVING SUM(a.requested_amount) > (
        SELECT AVG(total_by_product)
        FROM (SELECT SUM(requested_amount) AS total_by_product
              FROM Applications
              GROUP BY product_id) AS product_totals
    )
    """
    df5 = pd.read_sql(query5, conn)
    print(df5.to_string(index=False))
    
    conn.close()
    print("\n" + "=" * 80)
    print("АНАЛИТИКА АЯҚТАЛДЫ!")
    print("=" * 80)

if __name__ == '__main__':
    run_analytics()