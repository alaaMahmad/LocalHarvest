
from django.conf import settings
from google import genai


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
    Suggest exactly one category from the supplied database categories.
    The caller must validate the result against the same list.
    """
    categories = [category.strip() for category in existing_categories if category.strip()]

    if not categories:
        raise ValueError("لا توجد فئات سابقة في قاعدة البيانات لاقتراح فئة منها.")

    category_list = "\n".join(f"- {category}" for category in categories)

    prompt = f"""
اختر الفئة الأنسب للمحصول من القائمة المسموح بها أدناه فقط.
لا تنشئ فئة جديدة ولا تعدّل أسماء الفئات.
أعد اسم فئة واحدة فقط، دون علامات اقتباس أو شرح.

اسم المحصول: {name}

الفئات المسموح بها:
{category_list}
"""
    return generate_ai_text(prompt).strip()
