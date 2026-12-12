import streamlit as st
import copy
import pandas as pd
from questions_for_v3 import QUESTIONS
from aki_model_version4 import *

st.subheader("Character Guesser (A Simple Akinator Simulator)")
st.caption("Think of a character from an anime, a movie, or a TV series. I will try to guess it.")

@st.cache_data
def load_data():
    return pd.read_csv("akinator_dataset_v3.csv")

table = load_data()


# state (where am I right now)
if "state" not in st.session_state:
    st.session_state["state"] = new_state(table)

# undo list: copies of earlier states, used by the Back button
if "undo" not in st.session_state:
    st.session_state.undo = []

state = st.session_state.state # a mere variable to store the state dictionary of the game, for convenience

reason = stop_reason(state)

if state["won"] is not None:
    st.success(f"I got it! Your character is {state['won']}.")
    st.write(f"Questions asked: {len(state['history'])} | Wrong guesses: {len(state['rejected'])}")

elif len(state["rejected"]) == len(table):
    st.error("You beat me! I tried every character.")

elif reason is not None:
    guess = guess_chara(state, table)
    st.subheader(f"Is your character **{guess}**?")
    col1, col2 = st.columns(2)

    if col1.button("Yes, correct!"):
        st.session_state.undo.append(copy.deepcopy(state)) # saves a complete copy of the current game state in the undo history so it can be restored later
        state["won"] = guess
        st.rerun()

    if col2.button("No, wrong"):
        st.session_state.undo.append(copy.deepcopy(state))
        reject_guess(state)
        st.rerun()

else:
    column_name = choose_question(state)
    question = QUESTIONS[column_name]
    question_number = len(state["history"]) + 1

    answer = st.radio(f"Q{question_number}: {question}", ["Yes", "Probably yes", "I don't know", "Probably not", "No"], index=None)

    if answer is not None:
        st.session_state.undo.append(copy.deepcopy(state))
        give_answer(state, column_name, answer)
        st.rerun()

if st.button("Back"):

    if st.session_state.undo:
        st.session_state.state = st.session_state.undo.pop()
        st.rerun()

if st.button("Restart Game"):
    st.session_state.state = new_state(table)
    st.session_state.undo = [] 
    st.rerun()




