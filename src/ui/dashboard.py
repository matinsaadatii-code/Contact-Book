"""
Contact Book - Streamlit Dashboard
اجرا (از ریشه‌ی پروژه):  python -m streamlit run src/ui/dashboard.py
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path


_root = Path(__file__).resolve().parents[2]  # src/ui/dashboard.py -> ریشه‌ی پروژه
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))


import pandas as pd
import streamlit as st
from pydantic import ValidationError
from streamlit_cookies_controller import CookieController

from src.utils.helper import helper_normalize_phone, helper_looks_like_phone
from src.schemas import ContactCreate, ContactUpdate
from src.service import (
    service_create_contact,
    service_update_contact,
    service_delete_contact,
    service_get_contacts,
    service_list_contacts,
    service_search_contacts,
    service_register_user,
    service_login_user,
    service_update_user,
    service_delete_user,
    service_create_session,
    service_get_user_by_token,
    service_logout_user,
)
from src.core.exceptions import (
    ContactNotFoundException,
    ContactAlreadyExistsException,
    UserAlreadyExistsException,
    InvalidCredentialsException,
    TooManyLoginAttemptsException,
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


COOKIE_NAME = "contact_book_token"
SESSION_DAYS = 7  # هم‌اندازه‌ی اعتبار session در service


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
    """تبدیل ContactRead (یا dict / آبجکت) به dict."""
    if isinstance(contact, dict):
        data = contact
    elif hasattr(contact, "model_dump"):
        data = contact.model_dump()
    else:
        data = vars(contact)
    return {f: data.get(f) for f in FIELDS}


def to_df(contacts) -> pd.DataFrame:
    df = pd.DataFrame([to_dict(c) for c in contacts], columns=FIELDS)
    return df.rename(columns=COLUMN_LABELS)


def show_table(df: pd.DataFrame):
    # سازگار با نسخه‌های جدید و قدیمی Streamlit
    try:
        st.dataframe(df, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True)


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


def current_user():
    return st.session_state.get("user")


def uid() -> int:
    return current_user().id


def load_contacts() -> list:
    try:
        return service_list_contacts(user_id=uid())
    except ContactNotFoundException:
        return []


# ---------------------------------------------------------------- session
def start_session(user):
    """session جدید می‌سازد و درخواست ذخیره‌ی cookie را ثبت می‌کند."""
    token = service_create_session(user.id)
    st.session_state["user"] = user
    st.session_state["token"] = token
    st.session_state["cookie_action"] = ("set", token, datetime.now() + timedelta(days=SESSION_DAYS))


def clear_session():
    st.session_state.pop("user", None)
    st.session_state.pop("token", None)
    st.session_state.pop("flash", None)
    st.session_state["cookie_action"] = ("remove", None, None)


def logout():
    token = st.session_state.get("token")
    if token:
        service_logout_user(token)
    clear_session()


def sync_cookie():
    """
    آخرین درخواست cookie را اجرا می‌کند. عمداً از session_state حذف نمی‌شود
    تا st.rerun() نتواند آن را قبل از رسیدن به مرورگر از بین ببرد.
    """
    action = st.session_state.get("cookie_action")
    if action is None:
        return

    kind, token, expires = action
    controller = CookieController()

    # کتابخانه بعد از ارسال دستور به مرورگر کش خودش را به‌روز می‌کند و
    # اگر کش هنوز خالی باشد خطا می‌دهد؛ دستور تا آن لحظه ارسال شده است.
    try:
        if kind == "set":
            controller.set(COOKIE_NAME, token, expires=expires, max_age=SESSION_DAYS * 24 * 60 * 60)
        else:
            controller.remove(COOKIE_NAME)
    except (KeyError, AttributeError, TypeError):
        pass


def restore_session():
    """ورود از روی cookie، و خارج کردن کاربری که session او دیگر معتبر نیست."""
    token = st.session_state.get("token")

    # بعد از خروج، st.context.cookies هنوز مقدار قدیمی را دارد
    if token is None and "cookie_action" not in st.session_state:
        token = st.context.cookies.get(COOKIE_NAME)

    if not token:
        return

    try:
        user = service_get_user_by_token(token)
    except InvalidCredentialsException:
        clear_session()
    else:
        st.session_state["user"] = user
        st.session_state["token"] = token


# ------------------------------------------------------------- auth pages
def page_auth():
    st.title("📇 دفترچه تلفن")
    show_flash()

    tab_login, tab_register = st.tabs(["ورود", "ثبت‌نام"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("نام کاربری", key="login_username")
            password = st.text_input("رمز عبور", type="password", key="login_password")
            submitted = st.form_submit_button("ورود", type="primary")

        if submitted:
            if not username.strip() or not password:
                st.error("نام کاربری و رمز عبور را وارد کنید.")
            else:
                try:
                    user = service_login_user(username.strip(), password)
                except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
                    st.error(str(e))
                else:
                    start_session(user)
                    st.rerun()

    with tab_register:
        st.caption(
            "نام کاربری: حداقل ۳ کاراکتر (حروف انگلیسی، عدد و _). "
            "رمز عبور: حداقل ۱۰ کاراکتر، بدون فاصله، شامل حرف، عدد و نماد."
        )
        with st.form("register_form"):
            username = st.text_input("نام کاربری", key="reg_username")
            password = st.text_input("رمز عبور", type="password", key="reg_password")
            repeat = st.text_input("تکرار رمز عبور", type="password", key="reg_repeat")
            submitted = st.form_submit_button("ثبت‌نام", type="primary")

        if submitted:
            if not username.strip() or not password:
                st.error("نام کاربری و رمز عبور را وارد کنید.")
            elif password != repeat:
                st.error("رمز عبور و تکرار آن یکسان نیستند.")
            else:
                try:
                    service_register_user(username.strip(), password)
                    user = service_login_user(username.strip(), password)
                except ValidationError as e:
                    show_validation_error(e)
                except UserAlreadyExistsException as e:
                    st.error(str(e))
                except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
                    st.error(str(e))
                else:
                    start_session(user)
                    flash("success", f"خوش آمدید، {user.username}! 🎉")
                    st.rerun()


# ------------------------------------------------------------------ pages
def page_dashboard():
    st.title("📊 داشبورد دفترچه تلفن")
    show_flash()

    df = to_df(load_contacts())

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

    show_table(df)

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

    try:
        result = service_create_contact(cc, user_id=uid())
    except ContactAlreadyExistsException:
        st.error("مخاطبی با این شماره تلفن از قبل وجود دارد.")
        return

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

    try:
        result = service_update_contact(current["id"], cu, user_id=uid())
    except ContactAlreadyExistsException:
        st.error("مخاطب دیگری با این شماره تلفن وجود دارد.")
        return
    except ContactNotFoundException:
        st.error("مخاطب پیدا نشد.")
        return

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
        try:
            service_delete_contact(current["id"], user_id=uid())
        except ContactNotFoundException:
            st.error("مخاطب پیدا نشد.")
            return

        flash("success", f"مخاطب «{current['name']}» حذف شد ✅")
        st.rerun()


def page_search():
    st.title("🔍 جستجو")

    tab_search, tab_get = st.tabs(["جستجو با متن", "دریافت با شناسه"])

    with tab_search:
        text = st.text_input("عبارت جستجو (نام یا شماره تلفن)")
        if text.strip():
            try:
                results = service_search_contacts(text, user_id=uid())
            except ContactNotFoundException:
                st.warning("مخاطبی پیدا نشد.")
            except ValueError as e:
                st.error(str(e))
            else:
                st.success(f"{len(results)} مخاطب پیدا شد.")
                show_table(to_df(results))

    with tab_get:
        item_id = st.number_input("شناسه‌ی مخاطب", min_value=1, step=1, value=1)
        if st.button("دریافت"):
            try:
                result = service_get_contacts(int(item_id), user_id=uid())
            except ContactNotFoundException:
                st.error("مخاطبی با این شناسه پیدا نشد.")
            else:
                st.json(to_dict(result))


def page_account():
    st.title("👤 حساب کاربری")
    show_flash()

    user = current_user()
    st.write(f"نام کاربری فعلی: **{user.username}**")

    tab_edit, tab_delete = st.tabs(["ویرایش حساب", "حذف حساب"])

    with tab_edit:
        st.caption("فیلدی که خالی بماند، تغییر نمی‌کند.")
        with st.form("account_update_form"):
            new_username = st.text_input("نام کاربری جدید")
            new_password = st.text_input("رمز عبور جدید", type="password")
            repeat = st.text_input("تکرار رمز عبور جدید", type="password")
            current_password = st.text_input("رمز عبور فعلی *", type="password")
            submitted = st.form_submit_button("ذخیره", type="primary")

        if submitted:
            new_username = blank_to_none(new_username)
            new_password = new_password or None

            if new_username is None and new_password is None:
                st.warning("چیزی برای تغییر وجود ندارد.")
            elif new_password is not None and new_password != repeat:
                st.error("رمز عبور جدید و تکرار آن یکسان نیستند.")
            elif not current_password:
                st.error("رمز عبور فعلی را وارد کنید.")
            else:
                try:
                    updated = service_update_user(
                        user.id,
                        current_password,
                        username=new_username,
                        new_password=new_password,
                    )
                except ValidationError as e:
                    show_validation_error(e)
                except (InvalidCredentialsException, UserAlreadyExistsException, TooManyLoginAttemptsException) as e:
                    st.error(str(e))
                except ValueError as e:
                    st.warning(str(e))
                else:
                    if new_password is not None:
                        start_session(updated)  # تغییر رمز همه‌ی sessionها را حذف می‌کند
                    else:
                        st.session_state["user"] = updated
                    flash("success", "حساب با موفقیت ویرایش شد ✅")
                    st.rerun()

    with tab_delete:
        st.warning("با حذف حساب، حساب شما و **همه‌ی مخاطبینتان** برای همیشه پاک می‌شوند.")
        with st.form("account_delete_form"):
            confirm_text = st.text_input("برای تأیید، عبارت DELETE را تایپ کنید")
            password = st.text_input("رمز عبور", type="password", key="delete_password")
            submitted = st.form_submit_button("حذف دائمی حساب")

        if submitted:
            if confirm_text.strip() != "DELETE":
                st.error("عبارت تأیید درست نیست.")
            elif not password:
                st.error("رمز عبور را وارد کنید.")
            else:
                try:
                    service_delete_user(user.id, password)
                except (InvalidCredentialsException, TooManyLoginAttemptsException) as e:
                    st.error(str(e))
                else:
                    clear_session()
                    flash("success", "حساب شما حذف شد.")
                    st.rerun()


# ------------------------------------------------------------------- main
PAGES = {
    "📊 داشبورد": page_dashboard,
    "➕ افزودن": page_create,
    "✏️ ویرایش": page_update,
    "🗑️ حذف": page_delete,
    "🔍 جستجو": page_search,
    "👤 حساب کاربری": page_account,
}

restore_session()
sync_cookie()

if current_user() is None:
    page_auth()
else:
    with st.sidebar:
        st.header("📇 دفترچه تلفن")
        st.caption(f"کاربر: {current_user().username}")
        choice = st.radio("منو", list(PAGES.keys()), label_visibility="collapsed")
        st.divider()
        if st.button("🚪 خروج"):
            logout()
            st.rerun()

    PAGES[choice]()