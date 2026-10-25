from django.conf import settings
from google import genai
import json


def generate_ai_text(prompt):
    """
    Generate text with Gemini.
    API keys remain on the Django server.
    """
    api_key = settings.GEMINI_API_KEY
    model = settings.GEMINI_MODEL

    if not api_key:
        raise RuntimeError("مفتاح Gemini API غير مضبوط.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )

    text = (response.text or "").strip()

    if not text:
        raise RuntimeError("لم يُرجع الذكاء الاصطناعي نصًا.")

    return text


def generate_farm_description(name, governorate, area, address, instructions):
    prompt = f"""
أنت مساعد متخصص في كتابة أوصاف مهنية للمزارع المحلية.
اكتب وصفًا عربيًا واضحًا وجذابًا للمزرعة، مناسبًا لموقع زراعي.
استخدم المعلومات التي قدمها المستخدم فقط.
لا تخترع محاصيل أو شهادات أو ممارسات زراعية غير مذكورة.
اجعل الوصف فقرة واحدة، ولا تضف عنوانًا أو مقدمات.

اسم المزرعة: {name}
المحافظة: {governorate}
المنطقة: {area}
العنوان: {address}
تعليمات المستخدم: {instructions}

أعد نص الوصف فقط.
"""
    return generate_ai_text(prompt)


def generate_produce_description(name, category, season, instructions):
    prompt = f"""
أنت مساعد متخصص في كتابة أوصاف المحاصيل الزراعية المحلية.
اكتب وصفًا عربيًا موجزًا ومهنيًا للمحصول لعرضه في متجر إلكتروني.
لا تخترع معلومات عن المنشأ أو الجودة أو الفوائد الصحية أو أساليب الزراعة.
استخدم المعلومات المتاحة فقط، واجعل الوصف فقرة واحدة دون عنوان.

اسم المحصول: {name}
الفئة: {category}
الموسم: {season}
تعليمات المستخدم: {instructions}

أعد نص الوصف فقط.
"""
    return generate_ai_text(prompt)


def suggest_produce_category(name, existing_categories):
    """
    Return an existing matching category when appropriate.
    Otherwise, suggest a new category without adding it to the database.
    """
    categories = [
        category.strip()
        for category in existing_categories
        if category and category.strip()
    ]

    category_list = "\n".join(f"- {category}" for category in categories)

    prompt = f"""
أنت مساعد لتصنيف المنتجات الزراعية والغذائية.

اسم المنتج: {name}

التصنيفات الموجودة حاليًا:
{category_list if category_list else "لا توجد تصنيفات حاليًا."}

اتبع القواعد التالية:
1. إذا كان أحد التصنيفات الموجودة مناسبًا فعلًا للمنتج، اختره.
2. لا تختر تصنيفًا غير مناسب لمجرد أنه موجود في القائمة.
3. إذا لم يوجد تصنيف مناسب، اقترح تصنيفًا جديدًا واضحًا ومختصرًا.
4. مثال: إذا كان المنتج "حليب" ولا يوجد تصنيف مناسب له،
   يمكن اقتراح "منتجات الألبان".
5. لا تدّعِ أن التصنيف المقترح موجود بالفعل.
6. أعد النتيجة بصيغة JSON فقط، دون Markdown أو نص إضافي.

استخدم هذا الشكل:
{{
  "matched": true,
  "category": "اسم التصنيف الموجود أو سلسلة فارغة",
  "suggestion": "اسم التصنيف المقترح أو سلسلة فارغة",
  "reason": "توضيح موجز باللغة العربية"
}}

إذا لم تجد تصنيفًا مناسبًا:
- اجعل matched تساوي false.
- اجعل category سلسلة فارغة.
- ضع التصنيف الجديد في suggestion.

إذا وجدت تصنيفًا مناسبًا:
- اجعل matched تساوي true.
- ضع اسم التصنيف الموجود حرفيًا في category.
- اجعل suggestion سلسلة فارغة.
"""

    response = generate_ai_text(prompt)

    # إزالة علامات Markdown إن أضافها النموذج.
    cleaned = response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```json").removeprefix("```")
        cleaned = cleaned.removesuffix("```").strip()

    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "تعذر فهم نتيجة اقتراح التصنيف من الذكاء الاصطناعي."
        ) from exc

    matched = result.get("matched") is True
    category = str(result.get("category") or "").strip()
    suggestion = str(result.get("suggestion") or "").strip()
    reason = str(result.get("reason") or "").strip()

    # لا نقبل تصنيفًا موجودًا إلا إذا طابق القائمة فعلًا.
    existing_match = next(
        (item for item in categories if item.casefold() == category.casefold()),
        None,
    )

    if matched and existing_match:
        return {
            "matched": True,
            "category": existing_match,
            "suggestion": "",
            "reason": reason,
        }

    # إذا لم تتطابق النتيجة مع القائمة، نتعامل معها كاقتراح جديد.
    if not suggestion:
        suggestion = category

    if not suggestion:
        raise RuntimeError("لم يُرجع الذكاء الاصطناعي تصنيفًا صالحًا.")

    return {
        "matched": False,
        "category": "",
        "suggestion": suggestion,
        "reason": reason or "لا يوجد تصنيف مناسب ضمن الخيارات الحالية.",
    }


def generate_opportunity_description(title, opportunity_type, date, start_time, duration_hours, reward_amount, capacity, governorate, area, instructions):
    prompt = f"""
أنت مساعد متخصص في كتابة أوصاف واضحة وجذابة لمهام وفرص المساعدة الزراعية.
اكتب وصفًا عربيًا عمليًا يوضح طبيعة المهمة وما الذي سيساعد المشاركون في إنجازه، بصياغة مناسبة لموقع حصادنا المحلي.
استخدم المعلومات التي قدمها المستخدم فقط، ولا تخترع أعمالًا أو متطلبات أو مزايا غير مذكورة.
اجعل الوصف فقرة أو فقرتين قصيرتين دون عنوان أو مقدمات، وركّز على المهمة نفسها.

عنوان المهمة: {title}
نوع الفرصة: {opportunity_type}
تاريخ التنفيذ: {date}
وقت البدء: {start_time}
مدة العمل بالساعات: {duration_hours}
المكافأة الرمزية: {reward_amount}
عدد المشاركين المطلوب: {capacity}
المحافظة: {governorate}
المنطقة: {area}
تعليمات المستخدم: {instructions}

أعد وصف المهمة فقط.
"""
    return generate_ai_text(prompt)

