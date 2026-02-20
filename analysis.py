"""Здесь мы решили проанализировать имеющиеся у нас данные путем составления простых графиков,
 что в дальнейшем помогло нам при создании своих фич"""

# Импортируем необходимые библиотеки
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
# Загружаем данные из CSV-файла
df = pd.read_csv('students.csv', sep=';')

# График 1: Распределение оценок
plt.figure(figsize=(8, 5))
# Строим столбчатую диаграмму количества оценок
sns.countplot(data=df, x='grade', order=[0,1,2,3,4,5], color = "#9B0F0F")
# Устанавливаем заголовок графика
plt.title('Распределение оценок студентов')
# Подпись оси X
plt.xlabel('Оценка')
# Подпись оси Y
plt.ylabel('Количество записей')
# Сохраняем график в файл
plt.savefig('grade_distribution.png', dpi=300, bbox_inches='tight')
plt.close()
print("График сохранён: grade_distribution.png")


# График 2: Средняя оценка по предметам (только посетившие)
# Фильтруем данные: берём только тех, кто посетил занятие (attended == 1)
# Группируем по предмету, считаем среднюю оценку для каждого предмета
# as_index=False - чтобы 'subject' стал колонкой, а не индексом
# sort_values - сортируем по убыванию средней оценки (ascending=False)
grades_by_subject = df[df['attended'] == 1].groupby('subject', as_index=False)['grade'].mean().sort_values(ascending=False, by = 'grade')
plt.figure(figsize=(12, 6))
# Строим столбчатую диаграмму средней оценки по предметам
sns.barplot(x='subject', y='grade', color='lightgreen', data = grades_by_subject)
# Заголовок графика (уточняем, что это только среди посетивших)
plt.title('Средняя оценка по предметам (только среди посетивших)')
# Подпись оси X
plt.xlabel('Предмет')
# Подпись оси Y
plt.ylabel('Средняя оценка')
# Поворачиваем подписи для читаемости
plt.xticks(rotation=45, ha='right')
# Сохраняем график
plt.tight_layout()  # Убираем обрезание текста
plt.savefig('subject_average_grades.png', dpi=300, bbox_inches='tight')
plt.close()
print("График сохранён: subject_average_grades.png")


# График 3: Количество записей по предметам
plt.figure(figsize=(10, 6))
# Считаем, сколько всего записей (строк в данных) по каждому предмету
subject_counts = df['subject'].value_counts()
# Строим горизонтальную столбчатую диаграмму
sns.barplot(x=subject_counts.values, y=subject_counts.index, hue=subject_counts.index, palette='coolwarm', legend=False)
# Заголовок графика
plt.title('Количество записей по предметам')
# Подпись оси X
plt.xlabel('Число записей')
# Подпись оси Y
plt.ylabel('Предмет')
# Сохраняем график
plt.tight_layout()
plt.savefig('subject_record_counts.png', dpi=300, bbox_inches='tight')
plt.close()
print("График сохранён: subject_record_counts.png")
