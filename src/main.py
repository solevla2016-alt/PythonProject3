from src.views import main_page

if __name__ == "__main__":
    file_path = "../data/operations.xlsx"  # проверь путь!
    date = "2025-03-04 12:00:00"

    result = main_page(date, file_path)
    print(result)
