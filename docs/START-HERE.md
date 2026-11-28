# Toughening Console — اجرای سریع

## محیط توسعه (Development Environment)

* **پروژه:** `D:\PMC\Documents\PlatformIO\Projects\Toughening`
* **پایتون:** `pc\venv\Scripts\python.exe` (Python 3.13.0 در virtual environment)
* **پلتفرم:** Windows 10 64-bit
* **مدل سنسورها:** ۳۲ ورودی فشار مستقل برای ۳۲ نازل و دو ورودی دمای مشترک (بالا و پایین)، در مجموع ۳۴ کانال فعال. ظرفیت فیزیکی مالتی‌پلکسر/ADC برابر ۶۴ مسیر است؛ ۳۰ مسیر در مدل فعلی تخصیص ندارند.
* **فایل‌های اصلی:**
  - `pc/server.py` — سرور FastAPI + WebSocket
  - `pc/simulator.py` — شبیه‌ساز پروتکل
  - `pc/demo_feed.py` — داده نمایشی
  - `firmware/src/main.cpp` — فیرم‌ویر ESP32
* **پیش‌نیازها:** Python packages در `pc/venv/` نصب شده‌اند (FastAPI, uvicorn, pyserial, etc.)

## ۱) سرور
```bat
cd /d D:\PMC\Documents\PlatformIO\Projects\Toughening && pc\venv\Scripts\python.exe -m pc.server
```
مرورگر: http://localhost:8000/  (اگر نسخه قبلی دیده شد: Ctrl + F5)

## ۲) داده
* دستگاه واقعی / شبیه‌ساز قراردادی (فقط مقادیر ۰ و null):
  `pc\venv\Scripts\python.exe pc\simulator.py --loop`
* **داده نمایشی** برای دیدن کامل رابط (۱۶ ایستگاه، ۲۴ ساعت سابقه، رویدادها):
  `pc\venv\Scripts\python.exe -m pc.demo_feed`
  حذف داده نمایشی: `pc\venv\Scripts\python.exe -m pc.demo_feed --purge`

> داده نمایشی ساختگی است، با پیشوند `demo:` ذخیره می‌شود و هیچ معنای کالیبراسیون ندارد.

## صفحات
| مسیر | محتوا |
|---|---|
| `#/dashboard` | نوار وضعیت، دو دمای مشترک بالا/پایین، ۱۶ ایستگاه با فشار دو نازل، نمودار سوابق ایستگاه انتخابی |
| `#/stations/7` | صفحه کامل ایستگاه: نمودار بزرگ، بازه دلخواه، جدول چرخه‌ها، خروجی CSV |
| `#/events` | آلارم‌ها، رویدادهای سیستم، تغییر تنظیمات، ازدست‌رفتن داده |
| `#/reports` | سازنده گزارش: بازه، ایستگاه‌ها، نوع رکورد، پیش‌نمایش، CSV / JSON / چاپ PDF |
| `#/settings` | تم (۶ تم)، رنگ تأکید، گوشه‌ها، تراکم، انیمیشن، قلم، اندازه متن، ارقام، زبان، تقویم، ساعت، بازه پیش‌فرض، واحدها، نام ایستگاه‌ها، سیستم، تنظیمات دستگاه (قفل) |

## مدل داده و مهاجرت
* قرارداد جاری: v1.2.0؛ پیام زنده شامل فشار هر نازل و دو مقدار `shared_temperatures.upper/lower` است.
* سوابق قدیمی که دما را در هر نازل ذخیره کرده‌اند همچنان قابل خواندن هستند؛ نرم‌افزار آن‌ها را برای نمایش تاریخی به دو سمت بالا و پایین نگاشت می‌کند.
* سرور PC، شبیه‌ساز و داده نمایشی از مدل ۳۴ کاناله و دمای مشترک بالا/پایین استفاده می‌کنند. در این شاخه کد firmware تغییر نکرده است؛ نمونه‌برداری واقعی ADC/MUX و مهاجرت کالیبراسیون NVS باید جداگانه بررسی و پیاده‌سازی شوند. مقادیر زنده شبیه‌ساز placeholder هستند.

## فایل‌های جدید
* `pc/static/` — رابط کاربری (HTML/CSS/JS ماژولار، بدون CDN، فونت محلی Vazirmatn)
* `pc/history.py` — مدل خواندنی سوابق؛ endpointهای `/api/stations/overview`، `/api/stations/{id}/history`، `/api/events`، `/api/summary`
* `pc/demo_feed.py` — داده نمایشی
* `pc/tests/test_history_api.py` — تست‌ها
