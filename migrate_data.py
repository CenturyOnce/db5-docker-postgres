"""
Скрипт для миграции данных из SQLite в PostgreSQL.
Запускается ОДИН РАЗ после первого запуска Docker.
"""
import os
import django
import sqlite3

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'music_albums_project.settings')
django.setup()

from albums.models import Album

def migrate_data():
    sqlite_db_path = 'db.sqlite3'
    
    if not os.path.exists(sqlite_db_path):
        print("Файл db.sqlite3 не найден. Нечего мигрировать.")
        return
    
    print("Подключение к SQLite...")
    sqlite_conn = sqlite3.connect(sqlite_db_path)
    sqlite_cursor = sqlite_conn.cursor()
    
    sqlite_cursor.execute("SELECT title, artist, year, genre, tracks, country FROM albums_album")
    rows = sqlite_cursor.fetchall()
    
    print(f"Найдено {len(rows)} записей в SQLite.")
    
    created_count = 0
    for row in rows:
        title, artist, year, genre, tracks, country = row
        
        if not Album.objects.filter(title=title, artist=artist).exists():
            Album.objects.create(
                title=title,
                artist=artist,
                year=year,
                genre=genre,
                tracks=tracks,
                country=country or ''
            )
            created_count += 1
            print(f"  ✓ Мигрирован: {title} - {artist}")
        else:
            print(f"  ✗ Пропущен (дубликат): {title} - {artist}")
    
    sqlite_conn.close()
    print(f"\nМиграция завершена! Создано {created_count} записей в PostgreSQL.")

if __name__ == '__main__':
    migrate_data()