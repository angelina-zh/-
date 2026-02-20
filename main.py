

# Импорт модулей
from report_generator import generate_report
from problem_analysis import analyze_problem_subjects, analyze_stability, analyze_attendance_impact

# Вызов функции новой фичи и основной функции
if __name__ == "__main__":
    #Поддержка аргументов командной строки
    input_csv = sys.argv[1] if len(sys.argv) > 1 else 'students.csv'
    output_txt = sys.argv[2] if len(sys.argv) > 2 else 'report.txt'
    # Генерация основного отчёта
    generate_report(input_csv, output_txt)
    # Запуск дополнительного анализа, передаём:входной файл с данными,файл отчёта, имя файла для графика
    analyze_problem_subjects(
        input_file=input_csv,
        report_file=output_txt,
        plot_file='problem_subjects.png'
    )
    # Генерация основного отчета
    analyze_stability(input_csv, output_txt)
    analyze_attendance_impact(
        input_file=input_csv,
        report_file=output_txt
    )
    print("Анализ стабильности успеваемости завершён.")
    # Сообщение что график построился и доп. анализ проведен
    print("Анализ проблемных дисциплин завершён. График сохранён: problem_subjects.png")