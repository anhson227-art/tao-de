import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- Cấu hình trang ---
st.set_page_config(
    page_title="EdTech Gen - AI Exam Cloner",
    page_icon="📚",
    layout="centered"
)

# --- CSS tùy chỉnh để giao diện đẹp hơn ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stTextArea textarea {
        background-color: #ffffff;
        color: #333333;
    }
    h1 {
        color: #2563eb;
    }
    .stButton>button {
        background-color: #2563eb;
        color: white;
        border-radius: 10px;
        height: 3em;
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Header ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image("https://cdn-icons-png.flaticon.com/512/201/201612.png", width=60) # Icon minh họa
with col2:
    st.title("EdTech Gen: Tạo Đề Tương Tự")
    st.caption("Công cụ AI hỗ trợ giáo viên tạo biến thể bài tập từ đề gốc")

# --- Sidebar: Cấu hình API Key ---
with st.sidebar:
    st.header("⚙️ Cấu hình")
    api_key = st.text_input("Nhập Gemini API Key", type="password", help="Lấy API Key tại aistudio.google.com")
    st.info("Nếu chạy trên Streamlit Cloud, bạn nên cấu hình API Key trong phần Secrets.")
    
    st.divider()
    st.markdown("**Hướng dẫn:**")
    st.markdown("1. Nhập đề bài gốc hoặc tải ảnh lên.")
    st.markdown("2. Nhấn nút 'Tạo Đề Tương Tự'.")
    st.markdown("3. Sao chép kết quả để sử dụng.")

# --- Logic chính ---
def get_gemini_response(input_content, content_type="text"):
    if not api_key:
        st.error("Vui lòng nhập API Key để tiếp tục.")
        return None

    # Cấu hình Gemini
    genai.configure(api_key=api_key)
    
    # Sử dụng model flash cho tốc độ nhanh
    model = genai.GenerativeModel('gemini-1.5-flash')

    system_instruction = """
    Bạn là một chuyên gia Giáo dục và Lập trình Python (EdTech Expert). 
    Nhiệm vụ của bạn là phân tích một bài tập gốc và tạo ra một bài tập "Tương tự".
    
    Yêu cầu đầu ra:
    1. Đề bài mới: Giữ nguyên cấu trúc logic, dạng bài, nhưng thay đổi số liệu/ngữ cảnh.
    2. Độ khó: Tương đương.
    3. Trình bày: Markdown rõ ràng.
    4. Cấu trúc: 
       ## Đề bài tương tự (Mới)
       ...
       ## Lời giải gợi ý
       ...
       ## Đáp án
       ...
    """

    full_prompt = [system_instruction]
    
    if content_type == "text":
        full_prompt.append(f"Đây là đề bài gốc:\n{input_content}\n\nHãy tạo đề tương tự.")
    else:
        full_prompt.append("Hãy phân tích hình ảnh đề bài này và tạo ra một đề bài tương tự về logic và cách giải.")
        full_prompt.append(input_content) # input_content ở đây là object Image

    try:
        with st.spinner('Đang phân tích và tạo đề...'):
            response = model.generate_content(full_prompt)
            return response.text
    except Exception as e:
        st.error(f"Lỗi: {str(e)}")
        return None

# --- Giao diện Tabs ---
tab1, tab2 = st.tabs(["📝 Nhập Văn Bản", "📷 Tải Ảnh / Cắt PDF"])

generated_text = None

with tab1:
    st.subheader("Nhập nội dung đề bài gốc")
    text_input = st.text_area("Dán nội dung câu hỏi vào đây:", height=200, placeholder="Ví dụ: Cho hàm số y = x^3 - 3x...")
    
    if st.button("Tạo Đề Từ Văn Bản", key="btn_text"):
        if text_input:
            generated_text = get_gemini_response(text_input, "text")
        else:
            st.warning("Vui lòng nhập nội dung trước.")

with tab2:
    st.subheader("Tải lên ảnh chụp đề bài")
    uploaded_file = st.file_uploader("Chọn ảnh (JPG, PNG)", type=["jpg", "jpeg", "png"])
    
    image_input = None
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Ảnh đề bài gốc", use_column_width=True)
        image_input = image
    
    if st.button("Tạo Đề Từ Ảnh", key="btn_image"):
        if image_input:
            generated_text = get_gemini_response(image_input, "image")
        else:
            st.warning("Vui lòng tải ảnh lên trước.")

# --- Hiển thị kết quả ---
if generated_text:
    st.divider()
    st.subheader("✨ Kết Quả")
    st.markdown(generated_text)
    
    # Nút copy (Streamlit không hỗ trợ copy trực tiếp vào clipboard dễ dàng như JS, nên dùng code block để user copy)
    st.caption("Sao chép nội dung bên dưới:")
    st.code(generated_text, language='markdown')