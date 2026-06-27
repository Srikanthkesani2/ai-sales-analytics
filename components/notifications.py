"""Notification and alert components."""

import streamlit as st


def show_success(message: str) -> None:
    st.markdown(
        f'<div class="notification-success">✓ {message}</div>',
        unsafe_allow_html=True,
    )


def show_error(message: str) -> None:
    st.markdown(
        f'<div class="notification-error">✕ {message}</div>',
        unsafe_allow_html=True,
    )


def show_info(message: str) -> None:
    st.markdown(
        f'<div class="notification-info">ℹ {message}</div>',
        unsafe_allow_html=True,
    )
