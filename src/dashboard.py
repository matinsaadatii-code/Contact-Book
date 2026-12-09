
import sys
from pathlib import Path

_here = Path(__file__).resolve().parent
_root = _here.parent if _here.name == "src" else _here
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from src.utils.helper import helper_normalize_phone, helper_looks_like_phone
from src.schemas import ContactCreate, ContactUpdate
from src.service import (
    service_create_contact,
    service_update_contact,
    service_delete_contact,
    service_get_contacts,
    service_list_contacts,
    service_search_contacts,
)

st.set_page_config(page_title="دفترچه تلفن", page_icon="📇", layout="wide")

st.markdown(
    """
    <style>
    /* RTL فقط روی محتوا؛ خود .stApp و stSidebar دست نخورند تا باز/بسته شدن سایدبار خراب نشود */
    [data-testid="stMainBlockContainer"],
    .main .block-container,
    [data-testid="stSidebarUserContent"] {
        direction: rtl;
        text-align: right;
    }
    [data-testid="stDataFrame"], input, textarea { direction: ltr; text-align: left; }
    </style>
    """,
    unsafe_allow_html=True,
)

FIELDS = ["id", "name", "phone", "email", "address", "note"]
COLUMN_LABELS = {
    "id": "شناسه",
    "name": "نام",
    "phone": "تلفن",
    "email": "ایمیل",
    "address": "آدرس",
    "note": "یادداشت",
}


# ---------------------------------------------------------------- helpers
def to_dict(contact) -> dict:
    """تبدیل خروجی سرویس (مدل pydantic / dict / آبجکت) به dict."""
    if isinstance(contact, dict):
        data = contact
    elif hasattr(contact, "model_dump"):
        data = contact.model_dump()
    elif hasattr(contact, "dict"):
        data = contact.dict()
    else:
        data = vars(contact)
    return {f: data.get(f) for f in FIELDS}


def to_df(contacts) -> pd.DataFrame:
    rows = [to_dict(c) for c in contacts]
    df = pd.DataFrame(rows, columns=FIELDS)
    return df.rename(columns=COLUMN_LABELS)


def load_contacts() -> list:
    return service_list_contacts() or []


def flash(kind: str, msg: str):
    st.session_state["flash"] = (kind, msg)


def show_flash():
    if "flash" in st.session_state:
        kind, msg = st.session_state.pop("flash")
        getattr(st, kind)(msg)


def show_validation_error(e: ValidationError):
    st.error("خطای اعتبارسنجی:")
    for err in e.errors():
        loc = err["loc"][0] if err["loc"] else "?"
        st.write(f"- **{loc}**: {err['msg']}")


def contact_label(c) -> str:
    d = to_dict(c)
    return f"#{d['id']} — {d['name']} ({d['phone']})"


def blank_to_none(value: str):
    value = (value or "").strip()
    return value or None


# ------------------------------------------------------------------ pages
def page_dashboard():
    st.title("📇 داشبورد دفترچه تلفن")
    show_flash()

    contacts = load_contacts()
    df = to_df(contacts)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("تعداد کل مخاطبین", len(df))
    c2.metric("دارای ایمیل", int(df["ایمیل"].notna().sum()) if len(df) else 0)
    c3.metric("دارای آدرس", int(df["آدرس"].notna().sum()) if len(df) else 0)
    c4.metric("دارای یادداشت", int(df["یادداشت"].notna().sum()) if len(df) else 0)

    st.divider()
    st.subheader("همه‌ی مخاطبین")

    if df.empty:
        st.info("هنوز مخاطبی ثبت نشده است.")
        return

    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ دانلود CSV", csv, "contacts.csv", "text/csv")


def page_create():
    st.title("➕ افزودن مخاطب")

    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("نام *")
        phone = st.text_input("تلفن *")
        email = st.text_input("ایمیل")
        address = st.text_input("آدرس")
        note = st.text_area("یادداشت")
        submitted = st.form_submit_button("ثبت", type="primary")

    if not submitted:
        return

    if not name.strip():
        st.error("لطفاً نام را وارد کنید.")
        return
    if not phone.strip() or not helper_looks_like_phone(phone):
        st.error("لطفاً یک شماره‌ی تلفن معتبر وارد کنید.")
        return

    raw = {
        "name": name.strip(),
        "phone": helper_normalize_phone(phone),
        "email": blank_to_none(email),
        "address": blank_to_none(address),
        "note": blank_to_none(note),
    }

    try:
        cc = ContactCreate(**raw)
    except ValidationError as e:
        show_validation_error(e)
        return

    result = service_create_contact(cc)
    if result is None:
        st.error("مخاطبی با این شماره تلفن از قبل وجود دارد.")
    else:
        st.success("مخاطب با موفقیت ساخته شد ✅")
        st.json(to_dict(result))


def page_update():
    st.title("✏️ ویرایش مخاطب")
    show_flash()

    contacts = load_contacts()
    if not contacts:
        st.info("مخاطبی برای ویرایش وجود ندارد.")
        return

    by_label = {contact_label(c): to_dict(c) for c in contacts}
    selected = st.selectbox("مخاطب را انتخاب کنید", list(by_label.keys()))
    current = by_label[selected]

    st.caption("فیلدی که خالی بماند یا تغییر نکند، دست نمی‌خورد.")

    with st.form(f"update_form_{current['id']}"):
        name = st.text_input("نام", value=current["name"] or "")
        phone = st.text_input("تلفن", value=current["phone"] or "")
        email = st.text_input("ایمیل", value=current["email"] or "")
        address = st.text_input("آدرس", value=current["address"] or "")
        note = st.text_area("یادداشت", value=current["note"] or "")
        submitted = st.form_submit_button("ذخیره‌ی تغییرات", type="primary")

    if not submitted:
        return

    if phone.strip():
        if not helper_looks_like_phone(phone):
            st.error("شماره‌ی تلفن معتبر نیست.")
            return
        phone = helper_normalize_phone(phone)

    new_values = {
        "name": blank_to_none(name),
        "phone": blank_to_none(phone),
        "email": blank_to_none(email),
        "address": blank_to_none(address),
        "note": blank_to_none(note),
    }

    # فقط فیلدهایی که واقعاً تغییر کرده‌اند
    changes = {
        k: v for k, v in new_values.items()
        if v is not None and v != current.get(k)
    }

    if not changes:
        st.warning("چیزی برای تغییر وجود ندارد.")
        return

    try:
        cu = ContactUpdate(**changes)
    except ValidationError as e:
        show_validation_error(e)
        return

    result = service_update_contact(current["id"], cu)
    if result is None:
        st.error("مخاطب پیدا نشد.")
    else:
        st.success("مخاطب با موفقیت ویرایش شد ✅")
        st.json(to_dict(result))


def page_delete():
    st.title("🗑️ حذف مخاطب")

    contacts = load_contacts()
    if not contacts:
        st.info("مخاطبی برای حذف وجود ندارد.")
        return

    by_label = {contact_label(c): to_dict(c) for c in contacts}
    selected = st.selectbox("مخاطب را انتخاب کنید", list(by_label.keys()))
    current = by_label[selected]

    st.json(current)
    confirm = st.checkbox("مطمئنم که می‌خواهم این مخاطب حذف شود")

    if st.button("حذف", type="primary", disabled=not confirm):
        result = service_delete_contact(current["id"])
        if result is None:
            st.error("مخاطب پیدا نشد.")
        else:
            flash("success", f"مخاطب «{current['name']}» حذف شد ✅")
            st.rerun()


def page_search():
    st.title("🔍 جستجو")

    tab_search, tab_get = st.tabs(["جستجو با متن", "دریافت با شناسه"])

    with tab_search:
        text = st.text_input("عبارت جستجو")
        if text.strip():
            results = service_search_contacts(text) or []
            if results:
                st.success(f"{len(results)} مخاطب پیدا شد.")
                st.dataframe(to_df(results), use_container_width=True, hide_index=True)
            else:
                st.warning("مخاطبی پیدا نشد.")

    with tab_get:
        item_id = st.number_input("شناسه‌ی مخاطب", min_value=1, step=1, value=1)
        if st.button("دریافت"):
            result = service_get_contacts(int(item_id))
            if result is None:
                st.error("مخاطبی با این شناسه پیدا نشد.")
            else:
                st.json(to_dict(result))


# ------------------------------------------------------------------- main
PAGES = {
    "📊 داشبورد": page_dashboard,
    "➕ افزودن": page_create,
    "✏️ ویرایش": page_update,
    "🗑️ حذف": page_delete,
    "🔍 جستجو": page_search,
}

with st.sidebar:
    st.header("📇 دفترچه تلفن")
    choice = st.radio("منو", list(PAGES.keys()), label_visibility="collapsed")

PAGES[choice]()