import json
import pymongo
from config import mongo_config

# ============================================================
# MONGODB-ГЕ ЖҮКТЕУ
# ============================================================

def load_to_mongo():
    """Скоринг деректерін MongoDB-ге жүктеу"""
    
    print("=" * 60)
    print("MONGODB-ГЕ ЖҮКТЕУ")
    print("=" * 60)
    
    try:
        # JSON деректерін жүктеу
        with open('data/scoring_data.json', 'r', encoding='utf-8') as f:
            scoring_data = json.load(f)
        
        if not scoring_data:
            print("❌ Скоринг деректері жоқ!")
            print("Алдымен 'python src/generate_data.py' іске қосыңыз")
            return
        
        # MongoDB-ге қосылу
        client = pymongo.MongoClient(
            f"mongodb://{mongo_config['host']}:{mongo_config['port']}"
        )
        db = client[mongo_config['database']]
        collection = db['audit_payloads']
        
        # Ескі деректерді тазалау
        result = collection.delete_many({})
        print(f"🗑️ Ескі деректер жойылды: {result.deleted_count}")
        
        # Жаңа деректерді енгізу
        result = collection.insert_many(scoring_data)
        
        # Индекс жасау (кірістірілген өріске)
        collection.create_index("scoring_results.bki_history.score_value")
        collection.create_index("scoring_results.antifraud_flags.ip_risk_level")
        
        # Деректерді тексеру
        count = collection.count_documents({})
        
        print("=" * 60)
        print("MONGODB-ГЕ ЖҮКТЕЛДІ!")
        print("=" * 60)
        print(f"📊 Жазбалар саны: {count}")
        print(f"📂 Коллекция: audit_payloads")
        print(f"🗄️ Дерекқор: {mongo_config['database']}")
        print("=" * 60)
        
        client.close()
        
    except FileNotFoundError as e:
        print(f"❌ Файл табылмады: {e}")
        print("Алдымен 'python src/generate_data.py' іске қосыңыз")
    except pymongo.errors.ConnectionFailure as e:
        print(f"❌ MongoDB-ге қосылу мүмкін емес: {e}")
        print("MongoDB сервері қосылғанын тексеріңіз")
    except Exception as e:
        print(f"❌ Қате: {e}")

if __name__ == '__main__':
    load_to_mongo()