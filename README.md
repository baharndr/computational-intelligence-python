# Computational Intelligence — Programming Tasks

مجموعه تمرین‌های پیاده‌سازی‌شده برای درس **هوش محاسباتی** به زبان پایتون (بدون استفاده از توابع آماده کتابخانه‌ای برای پیاده‌سازی الگوریتم‌ها، مطابق صورت تمرین).

## ساختار ریپازیتوری

| پوشه | موضوع / تسک | فایل‌ها |
| :--- | :--- | :--- |
| `task1/` | شبکه هب برای تابع AND (حالت دوقطبی و رسم مرز تصمیم‌گیری) | `task1bahar.py`, `task1report.pdf` |
| `task2/` | شبکه هب برای تفکیک الگوی X از O (گرافیکی با Grid) | `task2bahar.py`, `hebb_x_o_dataset_400.csv` |
| `task3/` | پرسپترون تک‌لایه برای تابع AND ($\alpha=1, \theta=0.2$) | `task3bahar.py`, `task3report.pdf` |
| `task4/` | پرسپترون تک‌لایه برای تفکیک X از O | `task4bahar.py`, `task4report.pdf`, `hebb_x_o_dataset_400.csv` |
| `task5/` | پرسپترون تک‌لایه Multi-Category برای تفکیک X از O | `task5bahar.py`, `task5report.pdf`, `hebb_x_o_dataset_400.csv` |
| `task6/` | شبکه آدالاین برای تفکیک X از O | `task6bahar.py`, `task6report.pdf`, `hebb_x_o_dataset_400.csv` |
| `task7/` | پرسپترون دولایه برای تفکیک X از O | `task7bahar.py`, `task7report.pdf`, `hebb_x_o_dataset_400.csv` |
| `task8/` | پرسپترون دولایه با پس‌انتشار برای طبقه‌بندی تیروئید (مقایسه با MATLAB) | `task8bahar.py`, `thyroidInputs.xlsx`, `thyroidTargets.xlsx` |
| `task9/` | گزارش مقایسه عملکرد شبکه‌های عصبی (تسک‌های ۲، ۴، ۵، ۶ و ۷) | `task9bahar.pdf` |
| `task10/` | الگوریتم ژنتیک برای بیشینه‌سازی تابع $f(x)$ روی بازه $\{0, 1, \dots, 255\}$ | `task10.py` |
| `task11/` | الگوریتم ژنتیک برای مسئله TSP-51 | `main.py`, `TSP51.txt`, `index.html`, `style.css` |
| `task12/` | الگوریتم ژنتیک برای مسئله Eight Queens | `task12bahar.py`, `task12report.pdf` |

- `تحقیق شبکه عصبی.pdf` — بخش تحقیقی کاربرد شبکه‌های عصبی

## نحوه اجرا

1. مخزن را کلون کنید:
   ```bash
   git clone [https://github.com/baharndr/computational-intelligence-python.git](https://github.com/baharndr/computational-intelligence-python.git)
   cd computational-intelligence-python
