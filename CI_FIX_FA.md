# اصلاح CI و تست‌ها

مبنا: فایل foodonline-revised.zip، نه آخرین commit مخزن آنلاین (دسترسی به لاگ Job ناموفق ممکن نشد).

- migration جدید `menu/migrations/0003_category_options.py` گزینه‌های verbose_name و verbose_name_plural را با مدل Category هماهنگ می‌کند. migrationهای قبلی حذف یا بازنویسی نشده‌اند.
- Workflow قبلی با نسخه‌ای جایگزین شده که سه نسخه Python را حفظ می‌کند اما `fail-fast: false` دارد. کش pip برای عیب‌یابی حذف شده است؛ مراحل check، بررسی migration، migrate و test همگی فعال و اجباری باقی مانده‌اند.
- چهار تست برای یکپارچگی مدل منو و یک تست برای ویرایش مجاز غذا اضافه شده؛ تست عدم دسترسی به داده فروشنده دیگر نیز دقیق‌تر شده است.
- نتیجه: بررسی نحوی Python و ساختار YAML انجام شده، اما اجرای Django در محیط فعلی به دلیل در دسترس نبودن وابستگی‌ها ممکن نشده است. هیچ ادعایی مبنی بر موفقیت اجرای تست‌ها یا رفع قطعی همه خطاهای CI وجود ندارد.

## اجرای محلی در PowerShell (پس از فعال‌سازی محیط مجازی)

```powershell
python -m pip install -r requirements.txt
$env:DB_ENGINE = 'sqlite'
$env:DEBUG = 'True'
$env:EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
$env:SECRET_KEY = 'local-ci-only-not-for-production'
$env:CURRENCY_CODE = 'USD'
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py test --verbosity 2 --noinput
```

برای دیتابیس واقعی از تنظیمات بالا استفاده نکنید و قبل از migrate از داده‌ها پشتیبان بگیرید. اگر Job ناموفق ماند، نخستین traceback یا FAIL/ERROR را از Job قرمز بگیرید؛ پیام canceled به تنهایی علت را مشخص نمی‌کند.
