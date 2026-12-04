import streamlit as st

def injetar_css():
    st.markdown("""
    <style>
    /* Screenshake para erro */
    @keyframes shake {
      0% { transform: translate(0, 0); }
      20% { transform: translate(-8px, 4px); }
      40% { transform: translate(8px, -4px); }
      60% { transform: translate(-6px, 2px); }
      80% { transform: translate(6px, -2px); }
      100% { transform: translate(0, 0); }
    }
    .shake { animation: shake 0.5s ease-in-out; }
    
    /* Números flutuantes (XP) */
    @keyframes float-up {
      0% { opacity: 1; transform: translateY(0); }
      100% { opacity: 0; transform: translateY(-60px); }
    }
    .float-xp {
      animation: float-up 1.5s ease-out forwards;
      font-size: 24px; font-weight: bold; color: #FFD700;
    }
    
    /* Barra de tempo do evento de crise */
    .timer-bar {
      height: 20px; border-radius: 10px;
      background: linear-gradient(90deg, #2ECC71, #F39C12, #E74C3C);
      transition: width 1s linear;
    }
    
    /* Container de resultado com fade-in */
    .resultado-fade {
      animation: fadeIn 0.4s ease-in;
    }
    @keyframes fadeIn {
      from { opacity: 0; } to { opacity: 1; }
    }
    </style>
    """, unsafe_allow_html=True)