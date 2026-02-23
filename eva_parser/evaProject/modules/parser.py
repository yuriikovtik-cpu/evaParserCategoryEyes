import requests
import time
import os
import json
from .models import Discount
table_file = "../../eva_products.csv"


def get_content(request):
    categories = [
        ("Туші для вій", "303"),
        ("Олівці для очей", "304"),
        ("Підводки", "306"),
        ("Палетки тіней", "14612"),
        ("Розсипчасті тіні", "14615"),
        ("Кремові тіні", "14618"),
        ("Тіні-олівці", "14621"),
        ("Пігменти", "14624"),
        ("Накладні вії", "14627"),
        ("Основи під тіні", "14630"),
    ]

    base_url = "https://pwa-api.eva.ua/api/catalog/eva_catalog_default_ukr/product/_search"

    headers = {
        "accept": "application/json",
        "referer": "https://eva.ua/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    }

    for cat_name, cat_id in categories:
        print(f"\nПарсинг: {cat_name}")
        page_size = 50
        current_from = 0

        while True:
            request_data = {
                "_appliedFilters": [
                    {"attribute": "visibility", "value": {"in": [2, 3, 4]}, "scope": "default"},
                    {"attribute": "status", "value": {"in": [0, 1]}, "scope": "default"},
                    {"attribute": "category_ids", "value": {"in": [int(cat_id)]}, "scope": "default"},
                    {"attribute": "price", "value": {"gte": 1}, "scope": "catalog"}
                ],
                "_appliedSort": [],
                "_searchText": ""
            }

            params = {
                "from": current_from,
                "size": page_size,
                "request": json.dumps(request_data),
                "request_format": "search-query",
                "response_format": "compact",
                "sort": "catalog_weight:desc"
            }

            try:
                response = requests.get(base_url, params=params, headers=headers, timeout=15)

                if response.status_code != 200:
                    print(f"Помилка {response.status_code}")
                    break

                data = response.json()

                # Обробка різних форматів відповіді (список або об'єкт)
                if isinstance(data, list):
                    items = data
                elif isinstance(data, dict):
                    # Перевіряємо всі можливі місця, де можуть бути товари
                    items = data.get('hits', [])
                    if isinstance(items, dict):
                        items = items.get('hits', [])
                else:
                    items = []

                if not items:
                    print(f"Дані закінчилися або категорія порожня.")
                    break

                extracted_count = 0
                for item in items:
                    # У компактному режимі дані зазвичай лежать прямо в item
                    src = item.get('_source', item) if isinstance(item, dict) else {}

                    if not src: continue

                    old_price = src.get('original_price') or src.get('original_price_incl_tax')
                    current_price = src.get('price') or src.get('price_incl_tax')

                    if old_price and current_price and float(old_price) > float(current_price):
                        product_data = {
                            "category": cat_name,
                            "name": src.get('name'),
                            "code": str(src.get('id')),
                            "old_price": old_price,
                            "current_price": current_price,
                            "url": f"https://eva.ua/ua{src.get('url_path', '')}"
                        }
                        save_to_db(product_data)
                        extracted_count += 1

                print(f"Отримано {len(items)} од., збережено акційних: {extracted_count}")

                if len(items) < page_size:
                    break

                current_from += page_size
                time.sleep(0.2)

            except Exception as e:
                print(f"Помилка на зміщенні {current_from}: {e}")
                break


def save_to_db(data):
    obj, created = Discount.objects.update_or_create(
        code=data['code'],
        defaults=data
    )
