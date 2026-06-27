"""Loading state helpers."""

import streamlit as st


def with_spinner(label: str = "Processing..."):
    return st.spinner(label)


def show_page_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="main-header">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="sub-header">{subtitle}</div>', unsafe_allow_html=True)
