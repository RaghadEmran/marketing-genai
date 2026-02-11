import streamlit as st

from app.core.generator import chat_json
from app.core.prompts import build_generate_prompt
from app.core.images import generate_image

from app.rag.pipeline import save_uploaded_file, build_campaign_knowledge
from app.rag.retrieve import retrieve_context


WORKSPACE_ID = "default"


def _init_state():
    if "chat" not in st.session_state:
        st.session_state.chat = []
    if "last_text" not in st.session_state:
        st.session_state.last_text = None
    if "mode" not in st.session_state:
        st.session_state.mode = "full"
    if "knowledge_ready" not in st.session_state:
        st.session_state.knowledge_ready = False
    if "last_ingest_msg" not in st.session_state:
        st.session_state.last_ingest_msg = ""


def infer_platform_kind(text: str) -> str:
    t = (text or "").lower()
    if any(k in t for k in ["ستوري", "story", "ريل", "reel", "رييل", "reels", "تيك توك", "tiktok", "سناب", "snap"]):
        return "vertical"
    if any(k in t for k in ["يوتيوب", "youtube", "banner", "بنر", "wide", "landscape", "16:9"]):
        return "landscape"
    if any(k in t for k in ["انستغرام", "instagram", "feed", "بوست", "post", "4:5"]):
        return "portrait"
    return "portrait"


def build_art_direction_prompt(concept_text: str) -> str:
    return (
        "Create a finished, ready-to-publish commercial advertising image (final ad creative). "
        "High-end professional advertising style, premium look, modern, clean, visually striking. "
        "Cinematic lighting, sharp focus, professional color grading, realistic textures. "

        "Composition rules: "
        "Clear visual hierarchy. Main subject or product is dominant. "
        "Clean layout suitable for advertising. "

        "Text & typography inside the image: "
        "Text is OPTIONAL. If included, it MUST be in ENGLISH ONLY. "
        "DO NOT include Arabic text, Arabic letters, or right-to-left scripts. "
        "English text must be short, bold, readable, and clean. "
        "Avoid small fonts, avoid clutter, avoid long sentences. "

        "Promotional elements (only if relevant): "
        "Discount badges, percentage offers, limited-time labels, simple call-to-action phrases "
        "(e.g. '20% OFF', 'LIMITED TIME', 'SHOP NOW'). "

        "Style adaptation based on concept: "
        "Food → appetizing, warm, cinematic food photography. "
        "Beauty & skincare → clean, elegant, premium cosmetic look. "
        "Technology & B2B → minimal, corporate, confident, professional. "
        "Retail & e-commerce → conversion-focused, clean product presentation. "

        "General constraints: "
        "No watermark. No Arabic language. No mixed languages. "
        "No distorted text, no gibberish, no random symbols. "
        "No low-quality rendering or visual artifacts. "

        f"Advertising concept and context: {concept_text}"
    )




def run_app():
    st.set_page_config(page_title="AI Ad Studio", layout="centered")
    _init_state()

    st.title("AI Advertising Studio")

    # ====== شريط علوي بسيط: Mode + Knowledge ======
    top1, top2, top3, top4 = st.columns([1, 1, 1, 1])

    with top1:
        if st.button("✍️ نص", use_container_width=True):
            st.session_state.mode = "text"
            st.toast("الوضع: نص فقط")
    with top2:
        if st.button("🖼️ صورة", use_container_width=True):
            st.session_state.mode = "image"
            st.toast("الوضع: صورة فقط")
    with top3:
        if st.button("🎯 كامل", use_container_width=True):
            st.session_state.mode = "full"
            st.toast("الوضع: إعلان كامل")

    with top4:
        with st.popover("📎 Knowledge", use_container_width=True):
            st.caption("ارفعي ملفات البراند/المنتج هنا. بعد Ingest، سيستخدمها الشات تلقائيًا لمنع الهلوسة.")
            uploads = st.file_uploader(
                "Upload files (PDF/DOCX/TXT)",
                type=["pdf", "docx", "txt"],
                accept_multiple_files=True,
                key="knowledge_uploader",
            )

            if st.button("Ingest Knowledge", use_container_width=True):
                if not uploads:
                    st.warning("ارفعي ملف واحد على الأقل.")
                else:
                    try:
                        paths = []
                        for uf in uploads:
                            paths.append(save_uploaded_file(WORKSPACE_ID, uf))

                        result = build_campaign_knowledge(WORKSPACE_ID, paths)
                        if result.get("ok"):
                            st.session_state.knowledge_ready = True
                            st.session_state.last_ingest_msg = f"✅ Knowledge ready (chunks: {result.get('chunks', 0)})"
                            st.success(st.session_state.last_ingest_msg)
                        else:
                            st.session_state.knowledge_ready = False
                            st.session_state.last_ingest_msg = f"❌ {result.get('message', 'Ingest failed')}"
                            st.error(st.session_state.last_ingest_msg)
                    except Exception as e:
                        st.session_state.knowledge_ready = False
                        st.session_state.last_ingest_msg = f"❌ Ingest error: {str(e)}"
                        st.error(st.session_state.last_ingest_msg)

    if st.session_state.last_ingest_msg:
        st.info(st.session_state.last_ingest_msg)

    # ====== عرض المحادثة ======
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            if m.get("type") == "image":
                st.image(m["content"], width=512)
            else:
                st.markdown(m["content"])

    # ====== إدخال المستخدم ======
    user_input = st.chat_input("اكتب طلبك الإعلاني هنا… (مثال: اعلان ستوري لمحل مستحضرات تجميل بخصم 20% لمدة 3 أيام)")
    if not user_input:
        return

    st.session_state.chat.append({"role": "user", "content": user_input, "type": "text"})
    with st.chat_message("user"):
        st.markdown(user_input)

    brief = {
        "platform": "General",
        "tone": "Professional",
        "language": "Arabic",
        "audience": "General",
        "goal": "Advertising",
    }

    rag_context = ""
    if st.session_state.knowledge_ready:
        try:
            rag_context = retrieve_context(WORKSPACE_ID, user_input, top_k=6)
        except Exception:
            rag_context = ""

    # ====== توليد ======
    with st.chat_message("assistant"):
        with st.spinner("Working…"):
            generated_text = None

            # 1) نص
            if st.session_state.mode in ("text", "full"):
                try:
                    result = chat_json(
                        build_generate_prompt(
                            brief=brief,
                            user_request=user_input,
                            rag_context=rag_context,
                        )
                    )

                    if isinstance(result, dict) and result.get("error") == "NOT_ENOUGH_INFO":
                        msg = (
                            "NOT_ENOUGH_INFO:\n\n"
                            "لا توجد معلومات كافية في Knowledge لتوليد إعلان بدون هلوسة.\n"
                            "ارفعي ملف المنتج/البراند أو زوّديني بتفاصيل مثل: اسم البراند، نسبة الخصم، مدة العرض، المنتجات المشمولة، الشروط."
                        )
                        st.markdown(msg)
                        st.session_state.chat.append({"role": "assistant", "content": msg, "type": "text"})
                        return

                    generated_text = result.get("full", "")
                    if not generated_text.strip():
                        raise ValueError("Empty output")

                    st.session_state.last_text = generated_text
                    st.markdown(generated_text)
                    st.session_state.chat.append({"role": "assistant", "content": generated_text, "type": "text"})

                except Exception as e:
                    err = f"خطأ في توليد النص: {str(e)}"
                    st.error(err)
                    st.session_state.chat.append({"role": "assistant", "content": err, "type": "text"})
                    return

            # 2) صورة (بدون أي تعديل بعد التوليد)
            if st.session_state.mode in ("image", "full"):
                concept = generated_text or user_input
                kind = infer_platform_kind(user_input + " " + concept)

                # aspect_ratio فقط (بدون قصّ/resize محلي)
                if kind == "vertical":
                    aspect = "9:16"
                elif kind == "landscape":
                    aspect = "16:9"
                else:
                    aspect = "4:5"

                visual_prompt = build_art_direction_prompt(concept)

                try:
                    raw_img = generate_image(
                        visual_prompt,
                        aspect_ratio=aspect,
                        image_size="2K",  # رفعت الجودة مباشرة
                    )

                    # عرض الصورة الخام كما هي (بدون overlay / crop / edits)
                    st.image(raw_img, width=512)
                    st.session_state.chat.append({"role": "assistant", "content": raw_img, "type": "image"})

                except Exception as e:
                    err = f"خطأ في توليد الصورة: {str(e)}"
                    st.error(err)
                    st.session_state.chat.append({"role": "assistant", "content": err, "type": "text"})
                    return

    # ====== أزرار سريعة ======
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔁 أعِد توليد (تنويع)", use_container_width=True):
            st.rerun()
    with c2:
        if st.button("🧠 حسّن النص (أقوى CTA / أقصر / أكثر رسمية)", use_container_width=True):
            hint = "اكتب تعليمات التحسين في الرسالة القادمة مثل: اجعلها أقصر وCTA أقوى."
            st.session_state.chat.append({"role": "assistant", "content": hint, "type": "text"})
            st.rerun()
