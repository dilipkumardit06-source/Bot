import streamlit as st
import plotly.express as px
import pandas as pd
import gradio as gr
from streamlit.components.v1 import html

# --- Basic Theme Config ---
if "font_color" not in st.session_state:
    st.session_state.font_color = "#2c3e50"

theme = {"bg": "#f9f9f9", "card": "white"}

# --- Custom CSS ---
st.markdown(
    f"""
    <style>
    body {{
        background-color: {theme['bg']};
        font-family: 'Poppins', sans-serif;
        color: {st.session_state.font_color};
    }}
    .card {{
        border-radius: 15px;
        padding: 20px;
        background: {theme['card']};
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        margin-bottom: 20px;
        text-align: center;
    }}
    input[type="text"], input[type="number"] {{
        font-size: 1.4rem !important;
        padding: 10px !important;
    }}
    textarea {{
        font-size: 1.6rem !important;
        height: 100px !important;
        padding: 12px !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Title ---
st.markdown("<h1 style='text-align:center;'>💰 Personal Finance Dashboard</h1>", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.header("👤 User Profile")
    user_type = st.selectbox("Who are you?", ["Student", "Professional"])
    income = st.number_input("Monthly Income", min_value=0, step=100, format="%d")
    currency = st.selectbox("Currency", ["$", "₹"])

    st.markdown("---")
    st.subheader("Add Monthly Expenses")

    if "expenses" not in st.session_state:
        st.session_state.expenses = {}

    expense_col1, expense_col2 = st.columns([2, 1])
    with expense_col1:
        new_expense_name = st.text_input("Expense Name", placeholder="e.g. Travel")
    with expense_col2:
        new_expense_amount = st.number_input("Amount", min_value=0, step=50, format="%d")

    if st.button("Add Expense"):
        if new_expense_name.strip() == "":
            st.warning("Please enter an expense name.")
        else:
            st.session_state.expenses[new_expense_name.strip()] = new_expense_amount
            st.success(f"Added: {new_expense_name} - {currency}{new_expense_amount}")

    if st.session_state.expenses:
        st.markdown("### Current Expenses")
        keys_to_remove = []
        for k, v in st.session_state.expenses.items():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"- {k}: {currency}{v}")
            with col2:
                if st.button(f"❌ Remove {k}"):
                    keys_to_remove.append(k)
        for key in keys_to_remove:
            del st.session_state.expenses[key]

    st.markdown("---")

    if st.button("Generate Budget Summary"):
        st.session_state.show_summary = True
    else:
        if "show_summary" not in st.session_state:
            st.session_state.show_summary = False

# --- Main Dashboard ---
if st.session_state.show_summary:
    total_expense = sum(st.session_state.expenses.values())
    savings = income - total_expense

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f"<div class='card'><h3>💰 Income</h3><h2>{currency}{income}</h2></div>", unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            f"<div class='card'><h3>💸 Expenses</h3><h2>{currency}{total_expense}</h2></div>", unsafe_allow_html=True
        )
    with col3:
        savings_color = "#27ae60" if savings >= 0 else "#c0392b"
        st.markdown(
            f"<div class='card' style='color:{savings_color};'><h3>💵 Savings</h3><h2>{currency}{savings}</h2></div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div class='card'><h3>📊 Expense Breakdown</h3>", unsafe_allow_html=True)
    if st.session_state.expenses:
        df_expenses = pd.DataFrame({
            "Category": list(st.session_state.expenses.keys()),
            "Amount": list(st.session_state.expenses.values()),
        })
        fig = px.pie(
            df_expenses,
            names="Category",
            values="Amount",
            title="Expenses Breakdown",
            color_discrete_sequence=px.colors.sequential.RdBu,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add expenses to see the breakdown.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'><h3>💡 Savings Suggestions</h3>", unsafe_allow_html=True)
    if total_expense > income:
        st.warning("⚠️ Your expenses exceed your income! Consider these tips to improve:")
        st.markdown("""
            1. Track your spending carefully to identify unnecessary expenses.  
            2. Create a strict budget and stick to it every month.  
            3. Reduce discretionary spending like dining out or entertainment.  
            4. Look for ways to increase your income, such as freelancing or a side job.  
            5. Avoid taking new debts and focus on paying off existing ones.  
        """)
    elif savings < income * 0.2:
        st.info("You’re saving less than 20% of your income. Try these tips:")
        st.markdown("""
            1. Prioritize essential expenses and cut back on non-essentials.  
            2. Set up an automatic transfer to savings right after you get paid.  
            3. Use cashback apps or discounts to reduce regular expenses.  
            4. Plan meals and avoid impulse buying.  
            5. Review subscriptions and cancel those you rarely use.  
        """)
    else:
        st.success("Great job! You're saving a good portion of your income. Keep it up! Here are some tips to save even more:")
        st.markdown("""
            1. Invest your savings wisely to grow your wealth.  
            2. Review your budget monthly to optimize spending.  
            3. Keep an emergency fund for unexpected expenses.  
            4. Look for opportunities to refinance loans at lower rates.  
            5. Continue educating yourself about personal finance and money management.  
        """)
    st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("Add your expenses and click **Generate Budget Summary** from the sidebar.")

# --- Chat Interface with Gradio embedded in Streamlit ---
st.markdown("<hr>", unsafe_allow_html=True)
st.subheader("🤖 Ask a Financial Question")

# Simple bot logic
def simple_finance_bot(message, history):
    message = message.lower()
    if "save" in message:
        return "Try to save at least 20% of your income if possible."
    elif "debt" in message:
        return "Focus on paying off high-interest debt first."
    elif "budget" in message:
        return "A 50/30/20 rule is a great start: 50% needs, 30% wants, 20% savings."
    else:
        return "Ask me about saving money, budgeting, or managing debt!"

# Gradio UI
with gr.Blocks() as demo:
    chatbot = gr.Chatbot()
    msg = gr.Textbox(placeholder="Ask about budgeting, saving, or debt...", lines=2)
    clear = gr.Button("Clear")

    def respond(message, chat_history):
        response = simple_finance_bot(message, chat_history)
        chat_history = chat_history or []
        chat_history.append((message, response))
        return chat_history, ""

    msg.submit(respond, [msg, chatbot], [chatbot, msg])
    clear.click(lambda: None, None, chatbot, queue=False)

# Render Gradio directly inside Streamlit
with st.container():
    html(demo.render(), height=500)

# --- Deployment Instructions ---
with st.expander("📦 Deployment Instructions (for developers)"):
    st.markdown('''
**Using Git with Hugging Face Spaces**

```bash
# Use an access token when prompted for a password.
# Generate one here: https://huggingface.co/settings/tokens

git clone https://huggingface.co/spaces/dilipkumardd/Chatbot

# Install Hugging Face CLI
pip install -U "huggingface_hub[cli]"

# Download files (optional)
hf download dilipkumardd/Chatbot --repo-type=space

# After making changes:
git add .
git commit -am "Update space"
git push -u origin main''')