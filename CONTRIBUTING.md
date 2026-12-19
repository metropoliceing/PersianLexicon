# راهنمای مشارکت / Contributing
۱. حوزه و واژه را در Issue پیشنهاد کنید یا فایل JSONL جدید بسازید.
۲. هر سطر یک شیء شامل id, domain, canonical, aliases, source, review_status است.
۳. منبع و مجوز انتشار باید روشن باشد. نمونه‌های خودساخته را با source=original مشخص کنید.
۴. اطلاعات شخصی، داده مشتری، متن استانداردهای دارای حق نشر و صدای اشخاص بدون رضایت ممنوع است.
۵. آزمون python -m unittest discover -s tests و python validate.py data را اجرا کنید.
۶. PR به develop؛ بازبینی تخصصی و مجوز قبل از ادغام. پیشنهادها تا تأیید با review_status=pending باقی بمانند.
