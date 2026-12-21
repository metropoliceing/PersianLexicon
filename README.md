# PersianLexicon
واژه‌نامه عمومی و تخصصی فارسی برای ASR، TTS و سامانه‌های مکالمه.
An open, community-maintained Persian domain lexicon.
## وضعیت
مرحله آغاز توسعه؛ داده‌های نمونه هنوز اعتبارسنجی تخصصی و صوتی نشده‌اند.
## مشارکت
از طریق Fork و Pull Request یا Issue واژه، حوزه، تلفظ، معادل و منبع مجاز را پیشنهاد کنید. اطلاعات خصوصی، کاتالوگ مشتری و متن دارای حق نشر را ارسال نکنید.
راهنما: [CONTRIBUTING](CONTRIBUTING.md).
موتور همراه: https://github.com/metropoliceing/PersianVoiceCore

## جست‌وجوی آفلاین و داده‌های فنی

برای ارزیابی یک عبارت کامل، از [راهنمای جست‌وجو](docs/contractor-lookup-fa.md) استفاده کنید.
بستهٔ `data/technical.jsonl` شامل ۱۲۰ واژه از [فهرست اولیه](staging/technical_seed_20261221.jsonl) و ۱۲۷ معادل و اختصار انگلیسی پیشنهادی است.
حوزه‌ها با پیشوند `technical.` و یکی از نام‌های `network`، `geotechnical`، `concrete`، `electrical`، `mechanical`، `finance` و `project` مشخص می‌شوند.
برای مثال، فرمان دوم «ساختار شکست کار» را به عنوان نامزد بازبینی نشان می‌دهد.

```shell
python lookup.py WBS --domain technical.project
python lookup.py WBS --domain technical.project --include-pending
python validate.py data
python -m unittest discover -s tests -v
```

در حالت عادی فقط مدخل‌های تأییدشده نمایش داده می‌شوند. در حالت ارزیابی، معادل‌ها و اختصارهای پیشنهادی را پیش از استفاده با متخصص همان حوزه بررسی کنید.

## بسته‌های فارسی برای گفتار، نرم‌افزار، تجارت و آزمایشگاه

در شش فایل با پسوند `-fa.jsonl`، ۲۴۰ مدخل تألیفی و ۳۵۴ نام جایگزین، اختصار و صورت گفتاری پیشنهاد شده است. هر حوزه در این نوبت ۲۰ مدخل دارد. تمام این مدخل‌ها در انتظار بازبینی‌اند و در حالت عادی به موتور گفتار داده نمی‌شوند.

| موضوع | شناسه‌های حوزه |
| --- | --- |
| گفتار و صدا | `speech.recognition`، `speech.audio` |
| کنترل از راه دور | `software.remote` |
| فروش، رستوران و صورتحساب | `commerce.retail`، `commerce.dining`، `finance.billing` |
| آزمایشگاه | `laboratory.sample`، `laboratory.measurement`، `laboratory.soil`، `laboratory.asphalt`، `laboratory.concrete` |
| گزارش کارگاه | `project.field` |

برای نمونه، CBR هم در عملیات خاکی و هم در آزمایشگاه خاک آمده است. اگر حوزه مشخص نیست، نتیجه‌های هر دو حوزه را برای انتخاب به کاربر نشان دهید.

```shell
python lookup.py CBR --include-pending
python lookup.py "سی بی آر" --domain laboratory.soil --include-pending
python lookup.py "ای اس آر" --domain speech.recognition --include-pending
```
