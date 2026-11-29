from database.db import SessionLocal, init_db, save_research, get_research_history


init_db()

db = SessionLocal()

try:
    research = save_research(
        db,
        topic="Тестовая тема исследования",
        report="Это тестовый отчёт ResearchGPT."
    )

    print("Исследование сохранено!")
    print("ID:", research.id)

    history = get_research_history(db)

    print("\nИстория исследований:")

    for item in history:
        print(f"ID: {item.id}")
        print(f"Тема: {item.topic}")
        print(f"Отчёт: {item.report}")
        print(f"Дата: {item.created_at}")
        print("-" * 30)

finally:
    db.close()