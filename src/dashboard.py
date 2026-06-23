import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
from config import mysql_config

st.set_page_config(page_title="FinTech Dashboard", layout="wide")
st.title("🏦 Микроқаржылық API - Аналитикалық Дашборд")
st.markdown("---")

@st.cache_data
def load_data():
    conn = mysql.connector.connect(**mysql_config)
    apps = pd.read_sql("SELECT * FROM Applications", conn)
    users = pd.read_sql("SELECT * FROM Users", conn)
    products = pd.read_sql("SELECT * FROM CreditProducts", conn)
    logs = pd.read_sql("SELECT * FROM TransactionLogs", conn)
    conn.close()
    return apps, users, products, logs

apps, users, products, logs = load_data()

# Метрикалар
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📊 Барлық өтінімдер", len(apps))

with col2:
    approved = len(apps[apps['status'] == 'Approved'])
    st.metric("✅ Мақұлданған", approved)

with col3:
    pending = len(apps[apps['status'] == 'Pending'])
    st.metric("⏳ Күтуде", pending)

with col4:
    # TransactionLogs-та 'amount' бағанын қолданамыз
    total_commission = logs['amount'].sum() if not logs.empty else 0
    st.metric("💰 Комиссия", f"{total_commission:,.0f} ₸")

st.markdown("---")

# 1. Өтінім мәртебесі
st.subheader("📊 Өтінім мәртебесі бойынша бөлініс")

status_counts = apps['status'].value_counts().reset_index()
status_counts.columns = ['Мәртебе', 'Саны']

fig1 = px.pie(status_counts, values='Саны', names='Мәртебе', 
              title='Өтінімдер мәртебесі',
              color_discrete_sequence=px.colors.sequential.Blues_r)
st.plotly_chart(fig1, use_container_width=True)

# 2. Өнім бойынша өтінімдер
st.subheader("🏷️ Өнімдер бойынша өтінімдер")

app_by_product = apps.groupby('product_id').size().reset_index(name='count')
app_by_product = app_by_product.merge(products[['id', 'product_name']], left_on='product_id', right_on='id')

fig2 = px.bar(app_by_product, x='product_name', y='count',
              title='Өнімдер бойынша өтінімдер саны',
              labels={'count': 'Өтінімдер саны', 'product_name': 'Өнім'})
st.plotly_chart(fig2, use_container_width=True)

# 3. Күн бойынша өтінімдер
st.subheader("📅 Күндер бойынша өтінімдер")

apps['application_date'] = pd.to_datetime(apps['application_date'])
daily = apps.groupby(apps['application_date'].dt.date).size().reset_index(name='count')
daily.columns = ['Күн', 'Саны']

fig3 = px.line(daily, x='Күн', y='Саны',
               title='Күндер бойынша өтінімдер динамикасы',
               labels={'Саны': 'Өтінімдер саны', 'Күн': 'Күн'})
st.plotly_chart(fig3, use_container_width=True)

# 4. Комиссиялар
st.subheader("💰 Комиссиялар")

if not logs.empty:
    logs['transaction_date'] = pd.to_datetime(logs['transaction_date'])
    daily_comm = logs.groupby(logs['transaction_date'].dt.date)['amount'].sum().reset_index()
    daily_comm.columns = ['Күн', 'Комиссия']
    
    fig4 = px.bar(daily_comm, x='Күн', y='Комиссия',
                  title='Күндер бойынша комиссия сомасы',
                  labels={'Комиссия': 'Комиссия (₸)', 'Күн': 'Күн'})
    st.plotly_chart(fig4, use_container_width=True)

# 5. Пайдаланушылар бойынша статистика
st.subheader("👤 Пайдаланушылар бойынша статистика")

user_stats = apps.groupby('user_id').agg({
    'id': 'count',
    'requested_amount': 'sum'
}).reset_index()
user_stats.columns = ['user_id', 'өтінім_саны', 'жалпы_сома']
user_stats = user_stats.merge(users[['id', 'full_name']], left_on='user_id', right_on='id')
user_stats = user_stats.sort_values('өтінім_саны', ascending=False).head(10)

fig5 = px.bar(user_stats, x='full_name', y='өтінім_саны',
              title='Ең белсенді пайдаланушылар',
              labels={'өтінім_саны': 'Өтінімдер саны', 'full_name': 'Пайдаланушы'})
st.plotly_chart(fig5, use_container_width=True)

st.markdown("---")
st.caption(f"📅 Деректер жаңартылды: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}")