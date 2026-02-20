import pandas as pd
def generate_report(input_file='students.csv', output_file='report.txt'):
    # Загрузка данных
    df = pd.read_csv(input_file, sep=';', encoding='utf-8')

    # Средний балл по каждому студенту
    student_stats = df.groupby('name').agg(
        avg_grade=('grade', 'mean'),
        total_attended=('attended', 'sum'),
        total_classes=('attended', 'size')
    ).reset_index()
    student_stats['attendance_rate'] = student_stats['total_attended'] / student_stats['total_classes']

    # Студенты с самой высокой и низкой успеваемостью
    top_student = student_stats.loc[student_stats['avg_grade'].idxmax()]
    bottom_student = student_stats.loc[student_stats['avg_grade'].idxmin()]

    # Студенты с самой высокой и низкой посещаемостью
    most_attended_student = student_stats.loc[student_stats['attendance_rate'].idxmax()]
    least_attended_student = student_stats.loc[student_stats['attendance_rate'].idxmin()]

    # Наиболее и наименее посещаемые предметы
    subject_attendance = df.groupby('subject').agg(
        total_attended=('attended', 'sum'),
        total_classes=('attended', 'size')
    )
    subject_attendance['attendance_rate'] = subject_attendance['total_attended'] / subject_attendance['total_classes']
    most_attended_subject = subject_attendance['attendance_rate'].idxmax()
    least_attended_subject = subject_attendance['attendance_rate'].idxmin()

    # Формирование текстового отчёта
    # Переименуем колонки для вывода в отчёт
    student_stats_display = student_stats.rename(columns={
        'avg_grade': 'Средний балл',
        'total_attended': 'Посещено',
        'total_classes': 'Всего занятий',
        'attendance_rate': 'Процент посещаемости'
    })

    report_lines = [
        "Отчет об успеваемости студентов\n",
        "Средние показатели по студентам",
        student_stats_display.to_string(index=False, float_format="{:.2f}".format),
        "\nСтуденты с самым высоким/низким баллом/посещением",
        f"Студент с самым высоким средним баллом: {top_student['name']} ({top_student['avg_grade']:.2f})",
        f"Студент с самым низким средним баллом: {bottom_student['name']} ({bottom_student['avg_grade']:.2f})",
        f"Студент с самым высоким уровнем посещения: {most_attended_student['name']} ({most_attended_student['attendance_rate']:.1%})",
        f"Студент с самым низким уровнем посещения: {least_attended_student['name']} ({least_attended_student['attendance_rate']:.1%})",
        "\nПосещение по предметам",
        f"Наиболее посещаемый предмет: {most_attended_subject} ({subject_attendance.loc[most_attended_subject, 'attendance_rate']:.1%})",
        f"Наименее посещаемый предмет: {least_attended_subject} ({subject_attendance.loc[least_attended_subject, 'attendance_rate']:.1%})",
        "\n",
    ]

    # Сохранение отчёта
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"Отчёт успешно сохранён в '{output_file}'")