import os
import sys
import logging
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Настройка логирования для отслеживания этапов ETL
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Константы конфигурации (замените на ваши учетные данные)
DB_USER = "postgres"
DB_PASSWORD = "your_password"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "EcoMarket"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
DATA_DIR = "./data"  # Путь к папке с вашими CSV-файлами

# Порядок загрузки критически важен для соблюдения Foreign Key констреинтов
TABLES_TO_LOAD = [
    {"file": "countries.csv", "table": "bronze_countries", "is_sales": False},
    {"file": "cities.csv", "table": "bronze_cities", "is_sales": False},
    {"file": "categories.csv", "table": "bronze_categories", "is_sales": False},
    {"file": "products.csv", "table": "bronze_products", "is_sales": False},
    {"file": "shops.csv", "table": "bronze_shops", "is_sales": False},
    {"file": "employees.csv", "table": "bronze_employees", "is_sales": False},
    {"file": "customers.csv", "table": "bronze_customers", "is_sales": False},
    {"file": "sales.csv", "table": "bronze_sales", "is_sales": True}  # Таблица фактов загружается последней
]


def init_engine(url: str):
    """
    Инициализирует и тестирует соединение с базой данных PostgreSQL.
    
    :param url: Строка подключения к БД.
    :return: Объект соединения SQLAlchemy Engine.
    """
    try:
        engine = create_engine(url)
        # Простая проверка связи
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logging.info("Успешное подключение к базе данных EcoMarket.")
        return engine
    except SQLAlchemyError as e:
        logging.error(f"Ошибка при подключении к БД: {e}")
        sys.exit(1)


def prepare_database(engine):
    """
    Создает схему 'bronze', если она еще не существует.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS bronze;"))
            conn.commit()
        logging.info("Схема 'bronze' проверена/создана успешно.")
    except SQLAlchemyError as e:
        logging.error(f"Не удалось создать схему bronze: {e}")
        sys.exit(1)


def load_csv_to_bronze(engine, file_name: str, table_name: str, is_sales: bool = False):
    """
    Считывает CSV-файл и выполняет массовую загрузку в PostgreSQL (схема bronze)
    без использования циклов по строкам.
    
    :param engine: Объект SQLAlchemy Engine.
    :param file_name: Имя исходного CSV-файла.
    :param table_name: Целевое имя таблицы в БД.
    :param is_sales: Флаг для переключения на батчевую (chunk) загрузку.
    """
    file_path = os.path.join(DATA_DIR, file_name)
    
    if not os.path.exists(file_path):
        logging.error(f"Файл не найден: {file_path}. Пропуск таблицы {table_name}.")
        return

    logging.info(f"Начало загрузки файла {file_name} в таблицу bronze.{table_name}...")

    try:
        if is_sales:
            # Специфическая батчевая загрузка для огромной таблицы продаж (sales)
            chunk_size = 5000
            inserted_rows = 0
            
            # Читаем чанками
            for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                # Приводим названия колонок к нижнему регистру (best practice для Postgres)
                chunk.columns = [col.lower() for col in chunk.columns]
                
                # Массовая вставка чанка
                chunk.to_sql(
                    name=table_name,
                    con=engine,
                    schema='bronze',
                    if_exists='append',
                    index=False
                )
                inserted_rows += len(chunk)
                logging.info(f"Загружено пакетом: {inserted_rows} строк...")
                
            logging.info(f"Успешно: Таблица {table_name} полностью загружена (Всего строк: {inserted_rows}).")
            
        else:
            # Стандартная массовая загрузка для справочников
            df = pd.read_csv(file_path)
            df.columns = [col.lower() for col in df.columns]
            
            df.to_sql(
                name=table_name,
                con=engine,
                schema='bronze',
                if_exists='append',
                index=False
            )
            logging.info(f"Успешно: Таблица {table_name} загружена (Строк: {len(df)}).")

    except pd.errors.EmptyDataError:
        logging.error(f"Ошибка: Файл {file_name} пуст.")
    except SQLAlchemyError as e:
        logging.error(f"Ошибка SQLAlchemy при загрузке {table_name}: {e}")
    except Exception as e:
        logging.error(f"Непредвиденная ошибка при обработке {file_name}: {e}")


def main():
    """
    Основная функция управления ETL-пайплайном.
    """
    logging.info("Запуск ETL пайплайна для Bronze Layer...")
    
    # 1. Инициализация подключения
    engine = init_engine(DATABASE_URL)
    
    # 2. Подготовка схемы данных
    prepare_database(engine)
    
    # 3. Итерация по таблицам с соблюдением порядка зависимостей (FK)
    for target in TABLES_TO_LOAD:
        load_csv_to_bronze(
            engine=engine,
            file_name=target["file"],
            table_name=target["table"],
            is_sales=target["is_sales"]
        )
        
    logging.info("ETL пайплайн успешно завершил работу.")


if __name__ == "__main__":
    main()