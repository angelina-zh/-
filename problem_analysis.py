import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

#новый функционал
'''
Фича «Анализ проблемных дисциплин» - инструмент, предназначенный для 
выявления учебных курсов, в которых студенты систематически испытывают трудности. Она определяет 
такие дисциплины по двум ключевым критериям: средний балл по предмету ниже 3.2 или доля двоек превышает 20%. 
Такой подход позволяет не просто фиксировать текущее состояние, а своевременно обнаруживать 
зоны риска в образовательном процессе.
'''
def analyze_problem_subjects(input_file='students.csv', report_file='report.txt', plot_file='problem_subjects.png'):
    """
    Анализирует предметы и выявляет проблемные:
      - средний балл < 3.2
      - доля двоек > 20%
    Дописывает результат в конец отчёта и сохраняет график.
    """
    df = pd.read_csv(input_file, sep=';', encoding='utf-8')
    
    # Игнорируем записи об остутствии посещения(где оценка 0)
    df_valid = df[df['grade'] > 0]
    
    # Группируем данные по колонке 'subject' и вычисляем ср. балл, общее количество оценок и количество двоек
    subject_stats = df_valid.groupby('subject').agg(
        avg_grade=('grade', 'mean'),
        total_grades=('grade', 'size'),
        count_twos=('grade', lambda x: (x == 2).sum())
    ).reset_index()
    # Рассчитываем процент двоек от всех оценок
    subject_stats['fail_rate'] = subject_stats['count_twos'] / subject_stats['total_grades']
    #  Создаём булеву колонку 'is_problem', где True — если предмет проблемный, False — если нет 
    # (средний балл < 3.2 или доля двоек > 0,2)
    subject_stats['is_problem'] = (subject_stats['avg_grade'] < 3.2) | (subject_stats['fail_rate'] > 0.20)
    
    # создаем новую часть отчета для report
    problem_lines = ["\n--- Проблемные дисциплины ---"]
    if subject_stats['is_problem'].any():
        for _, row in subject_stats[subject_stats['is_problem']].iterrows():
            problem_lines.append(
                f"• {row['subject']} (ср. балл: {row['avg_grade']:.2f}, двоек: {row['fail_rate']:.1%})"
            )
    else:
        problem_lines.append("Проблемных дисциплин не выявлено.")
    
    # Записываем это в report
    with open(report_file, 'a', encoding='utf-8') as f:
        f.write('\n'.join(problem_lines))
    
    # начинаем строить график, сортируем предметы по среднему баллу
    subject_stats = subject_stats.sort_values('avg_grade')
    colors = ["#723434" if is_prob else "#90DD93" for is_prob in subject_stats['is_problem']]
    # Создаём графика, строим горизонтальную столбчатую диаграмму
    plt.figure(figsize=(10, 6))
    plt.barh(subject_stats['subject'], subject_stats['avg_grade'], color=colors, edgecolor='black')
    #Добавляем вертикальную линию на минимально допустимых 3.2 балла
    plt.axvline(3.2, color='gray', linestyle='--', linewidth=1, label='Средний балл = 3.2')
    # Создаем подписи осей, заголовок, устанавливаем диапазон оси X от 2 до 5, 
    # делаем поснение для горизонтальной линии, правим отступы, чтобы надписи не обрезались и сохраняем график в отдельный файлик
    plt.xlabel('Средний балл')
    plt.title('Средний балл по предметам')
    plt.xlim(2, 5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plot_file) 


def analyze_stability(input_file='students.csv', report_file='report.txt'):
    """ Анализирует стабильность успеваемости студентов:
Коэффициент вариации оценок
Наличие резких провалов (скачков): большой разности данных
Тренд на улучшение/ухудшение """

    df = pd.read_csv(input_file, sep=';', encoding='utf-8')

    #Убираем пропуски (оценка 0)
    df_valid = df[df['grade'] > 0].copy()

    #Добавляем порядковый номер записи для анализа тренда
    df_valid['record_order'] = range(len(df_valid))

    #Группируем по студентам
    student_stability = df_valid.groupby('name').agg(
        avg_grade=('grade', 'mean'),
        grade_std=('grade', 'std'),
        grade_count=('grade', 'size'),
        min_grade=('grade', 'min'),
        max_grade=('grade', 'max'),
        #Коэффициент вариации (стабильности)
        cv=('grade', lambda x: x.std() / x.mean() if x.mean() > 0 else 0),
        #Тренд
        trend=('record_order', lambda x:
        np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0)
    ).reset_index()

    #Классификация студентов
    conditions = [
        (student_stability['avg_grade'] >= 4.0) & (student_stability['cv'] <= 0.15),
        (student_stability['avg_grade'] >= 3.5) & (student_stability['cv'] > 0.3),
        (student_stability['avg_grade'] >= 3.0) & (student_stability['cv'] <= 0.2),
        (student_stability['trend'] > 0.01),
        (student_stability['trend'] < -0.01)
    ]

    categories = [
        'Стабильный отличник',
        'Нестабильный (резкие колебания)',
        'Стабильный середнячок',
        'Улучшается',
        'Ухудшается'
    ]

    student_stability['category'] = np.select(conditions, categories, default='Нет категории')

    #Формируем отчет
    stability_lines = [
        "\n Анализ стабильности студентов",
        "\n Классификация студентов"
    ]

    #Для каждой категории выводим студентов
    for category in ['Стабильный отличник', 'Улучшается', 'Нестабильный (резкие колебания)',
                     'Стабильный середнячок', 'Ухудшается']:
        cat_students = student_stability[student_stability['category'] == category]
        if len(cat_students) > 0:
            stability_lines.append(f"\n{category}:")
            for _, row in cat_students.iterrows():
                stability_lines.append(
                    f"  {row['name']} (ср. балл: {row['avg_grade']:.2f}, "
                    f"стабильность: {1 / row['cv']:.1f} разброс: {row['grade_std']:.2f})"
                )

    #Топ-5 самых стабильных
    stability_lines.append("\n Топ-5 самых стабильных студентов")
    top_stable = student_stability.nsmallest(5, 'cv')[['name', 'avg_grade', 'cv']]
    for _, row in top_stable.iterrows():
        stability_lines.append(
            f"  {row['name']}: ср. балл {row['avg_grade']:.2f}, "
            f"коэфф. вариации {row['cv']:.3f}"
        )

    #Самые нестабильные
    stability_lines.append("\n Топ-5 самых нестабильных студентов")
    top_unstable = student_stability.nlargest(5, 'cv')[['name', 'avg_grade', 'cv']]
    for _, row in top_unstable.iterrows():
        stability_lines.append(
            f"  {row['name']}: ср. балл {row['avg_grade']:.2f}, "
            f"коэфф. вариации {row['cv']:.3f}"
        )

    #Дописываем в отчет
    with open(report_file, 'a', encoding='utf-8') as f:
        f.write('\n'.join(stability_lines))

    plt.figure(figsize=(12, 8))

    colors = {
        'Стабильный отличник': '#2E7D32',
        'Нестабильный (резкие колебания)': '#C62828',
        'Стабильный середнячок': '#1565C0',
        'Улучшается': '#FF8F00',
        'Ухудшается': '#6A1B9A',
        'Нет категории': '#78909C'
    }
    """После построения точечной диаграммы станет ясно, 
    что у нас у всех студентов категория 'улучшается' 
    и точки будут только оранжевого цвета, 
    впрочем это было ясно еще на моменте с передачей данных в отчет,
    но, на мой взгляд, важно было подчеркнуть это и сейчас, 
    составляя график"""

    #Точечная диаграмма: средний балл и стабильность
    for category in student_stability['category'].unique():
        subset = student_stability[student_stability['category'] == category]
        plt.scatter(subset['avg_grade'], subset['cv'],
                    label=category, color=colors.get(category, '#000000'),
                    alpha=0.7, s=100)

    plt.axhline(y=0.2, color='blue', linestyle='--', alpha=0.5, label='Порог нестабильности')
    plt.axvline(x=3.5, color='gray', linestyle='--', alpha=0.5, label='Порог хорошей успеваемости')

    plt.xlabel('Средний балл')
    plt.ylabel('Коэффициент вариации (меньше = стабильнее)')
    plt.title('Стабильность успеваемости студентов')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('student_stability.png', dpi=300, bbox_inches='tight')
    print("Анализ стабильности завершён. График: student_stability.png")

def analyze_attendance_impact(input_file='students.csv', report_file='report.txt'):
    """
    Анализирует влияние посещаемости на оценки:
      - Строит график посещаемость vs оценка
      - Определяет порог посещаемости для достижения оценок 3.0+
      - Формирует простые рекомендации
    """
    import pandas as pd
    import matplotlib.pyplot as plt

    # Загрузка данных
    """Чтение CSV-файла с разделителем ';'"""
    df = pd.read_csv(input_file, sep=';', encoding='utf-8')

    # 1. Подготовка данных: для каждого студента по каждому предмету
    """Группировка данных по студентам и предметам"""
    student_subject_stats = df.groupby(['name', 'subject']).agg(
        attendance_rate=('attended', 'mean'),  # процент посещаемости
        avg_grade=('grade', 'mean')  # средняя оценка
    ).reset_index()

    # Фильтруем только тех, кто хоть раз посещал занятия
    """Отбор студентов, которые посещали занятия (чтобы избежать деления на ноль)"""
    student_subject_stats = student_subject_stats[student_subject_stats['attendance_rate'] > 0]

    # 2. Построение графика рассеяния для всех предметов
    """Создание scatter plot для визуализации связи посещаемости и оценок"""
    plt.figure(figsize=(12, 8))

    # Разные цвета для разных уровней оценок
    """Цветовая дифференциация точек в зависимости от средней оценки"""
    colors = []
    for grade in student_subject_stats['avg_grade']:
        if grade >= 3.0:
            colors.append('#2E7D32')  # зеленый для отличных оценок
        elif grade >= 2.0:
            colors.append('#FF8F00')  # оранжевый для хороших оценок
        else:
            colors.append('#C62828')  # красный для низких оценок

    # Построение scatter plot
    """Построение точечной диаграммы"""
    plt.scatter(
        student_subject_stats['attendance_rate'] * 100,  # переводим в проценты
        student_subject_stats['avg_grade'],
        c=colors,
        alpha=0.6,
        s=40,
        edgecolors='black',
        linewidth=0.5
    )

    # 3. Определение порога посещаемости для высоких оценок
    """Анализ минимальной посещаемости, необходимой для получения оценок 3.0+"""
    high_performers = student_subject_stats[student_subject_stats['avg_grade'] >= 3.0]

    if not high_performers.empty:
        # Минимальная посещаемость среди отличников
        min_attendance_for_high_grade = high_performers['attendance_rate'].min() * 100
        # Средняя посещаемость среди отличников
        avg_attendance_for_high_grade = high_performers['attendance_rate'].mean() * 100

        # Добавление пороговой линии на график
        """Визуализация порогового значения на графике"""
        plt.axvline(
            x=min_attendance_for_high_grade,
            color='green',
            linestyle='--',
            alpha=0.7,
            linewidth=2,
            label=f'Минимум для 3.0+: {min_attendance_for_high_grade:.1f}%'
        )

        # Область высокой посещаемости
        """Выделение области с высокой посещаемостью"""
        plt.axvspan(min_attendance_for_high_grade, 100, alpha=0.1, color='green',
                    label='Зона высокой успеваемости')
    else:
        min_attendance_for_high_grade = None
        avg_attendance_for_high_grade = None

    # 4. Настройка графика
    """Настройка визуальных параметров графика"""
    plt.xlabel('Процент посещаемости (%)', fontsize=12)
    plt.ylabel('Средний балл', fontsize=12)
    plt.title('Влияние посещаемости на успеваемость студентов', fontsize=14, pad=20)

    # Легенда
    """Добавление пояснений к графику"""
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#2E7D32', alpha=0.6, edgecolor='black', label='Оценка 3.0+'),
        Patch(facecolor='#FF8F00', alpha=0.6, edgecolor='black', label='Оценка 2.0-2.9'),
        Patch(facecolor='#C62828', alpha=0.6, edgecolor='black', label='Оценка < 2.0')
    ]
    plt.legend(handles=legend_elements, loc='upper left')

    # Сетка и пределы
    """Настройка сетки и границ графика"""
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.xlim(0, 105)
    plt.ylim(0, 5.5)

    # Сохранение графика
    """Сохранение графика в файл"""
    plt.tight_layout()
    plt.savefig('attendance_impact.png', dpi=300)
    plt.close()

    # 5. Формирование отчета
    """Добавление результатов анализа в общий отчет"""
    report_lines = [
        "\n--- Анализ влияния посещаемости на успеваемость ---",
        "\nРезультаты анализа:"
    ]

    if min_attendance_for_high_grade is not None:
        report_lines.extend([
            f"• Минимальная посещаемость для получения оценки 3.0+: {min_attendance_for_high_grade:.1f}%",
            f"• Средняя посещаемость студентов с оценками 3.0+: {avg_attendance_for_high_grade:.1f}%",
            f"• Количество студентов с оценками 3.0+: {len(high_performers)}",
            "\nРекомендации:",
            f"• Для достижения высоких оценок рекомендуется посещать не менее {min_attendance_for_high_grade:.0f}% занятий",
            f"• Целевой показатель посещаемости: {avg_attendance_for_high_grade:.0f}% и выше",
            "\nВизуализация:",
            "• График 'attendance_impact.png' сохранен в текущей директории"
        ])
    else:
        report_lines.append("Недостаточно данных для анализа порога посещаемости")

    # 6. Дополнительный анализ по предметам
    """Анализ порогов посещаемости для каждого предмета отдельно"""
    report_lines.append("\n\nПороги посещаемости по предметам (для оценок 3.0+):")

    subjects_analysis = []
    for subject in df['subject'].unique():
        subject_data = student_subject_stats[student_subject_stats['subject'] == subject]
        subject_high = subject_data[subject_data['avg_grade'] >= 3.0]

        if not subject_high.empty and len(subject_high) >= 3:
            min_att = subject_high['attendance_rate'].min() * 100
            avg_att = subject_high['attendance_rate'].mean() * 100
            subjects_analysis.append({
                'subject': subject,
                'min_attendance': min_att,
                'avg_attendance': avg_att,
                'high_performers': len(subject_high)
            })

    # Сортировка по минимальной посещаемости
    subjects_analysis.sort(key=lambda x: x['min_attendance'])

    for i, subj in enumerate(subjects_analysis[:5], 1):  # Топ-5 предметов
        report_lines.append(
            f"{i}. {subj['subject']}: минимум {subj['min_attendance']:.1f}%, "
            f"в среднем {subj['avg_attendance']:.1f}% "
            f"({subj['high_performers']} студента/ов)"
        )

    # 7. Запись в отчет
    """Добавление результатов анализа в общий отчет"""
    with open(report_file, 'a', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

    print("Анализ влияния посещаемости завершен.")
    print(f"График сохранен: attendance_impact.png")
    print(f"Результаты добавлены в {report_file}")