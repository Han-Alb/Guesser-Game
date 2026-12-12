# Machine Learning Lab Project (Version no.3)

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from questions_for_v3 import QUESTIONS 

# %%
df = pd.read_csv("akinator_dataset_v3.csv")

df.shape
df.head()
# %%
y = df["name"]
x = df.drop(columns=["name"])

print("X shape:", x.shape)
print("y shape:", y.shape)
print("Feature columns:", list(x.columns))

# %%
print("The total number of missing values:", df.isna().sum().sum())
print("Duplicated names    :", df["name"].duplicated().sum()) # names of characters
print("Identical fact rows :", x.duplicated(keep=False).sum()) # their features
print("Unknown (0.5) cells :", int((x == 0.5).sum().sum()))
print("Columns without a question:", [c for c in x.columns if c not in QUESTIONS])

# %%
# make the option answers to see how each model will trats it
ANSWER_VALUES = {"Yes": 1.0, "Probably yes": 0.75, "I don't know": 0.5, "Probably not": 0.25, "No": 0.0}

# %%
# the main hyperparameters
FLOOR = 0.10
THRESHOLD = 0.90
MAX_QUESTIONS = 20
EXTRA_QUESTIONS = 5
MIN_GAIN = 0.01         # a question that removes less than 0.01 bits is not worth asking
SEED = 0                # makes the random wrong answers in the evaluation repeatable

# %%
dt_clf = DecisionTreeClassifier(random_state=42)
dt_clf.fit(x, y)
print("Training accuracy", dt_clf.score(x, y))

# %%
def get_answer(character_row, column, number, wrong_at=(), idk_at=()):
    fact = character_row[column]
    if number in idk_at or fact == 0.5:
        return "I don't know"

    if fact == 1:
        truth = "Yes"
    else:
        truth = "No"

    if number in wrong_at:            # a mistake: give the opposite answer
        if truth == "Yes":
            return "No"
        return "Yes"
    return truth

def run_tree_loop(model, character_row, wrong_at=(), idk_at=()):
    tree = model.tree_
    node, asked = 0, 0
    while tree.children_left[node] != -1:                 # -1 means: this node is a leaf
        column = x.columns[tree.feature[node]]
        asked += 1
        answer = get_answer(character_row, column, asked, wrong_at, idk_at)
        value = ANSWER_VALUES[answer]
        node = tree.children_right[node] if value > tree.threshold[node] else tree.children_left[node]
    return model.classes_[np.argmax(tree.value[node][0])], asked # return guess and number of questions asked

# %%
# A quick check: when a "perfect" player thinking of Monkey D. Luffy, he/she made no mistakes
luffy = df[df["name"] == "Monkey D. Luffy"].iloc[0]
print(run_tree_loop(dt_clf, luffy))

# %% [markdown]
# This tree do not tolerate mistakes. One wrong answer and we will never be able to recover from it. So even when the playes is not sure and do not know the answer, the tree will treat it as True (fulfills the condition), which might lead to the wrong guess.

# %% [markdown]
# ---

# %% [markdown]
# ### <span style="color:rgb(70,130,180)">The noisy decision tree (mixed version)</span>

# %%
# people make mistakes, so this is a stratigy to prevent wrong predictions based on that. Hence, noisy copies
def make_noisy_copies(x, y, n_flipes, copies, seed):
    rng = np.random.default_rng(seed)
    noisy_rows, labels = [], []

    for _ in range(copies):
        for i in range(len(x)):
            row = x.iloc[i].to_numpy().copy()
            flip_positions = rng.choice(len(row), size = n_flipes, replace = False)
            row[flip_positions] = 1 - row[flip_positions]
            noisy_rows.append(row)
            labels.append(y.iloc[i])

    return pd.DataFrame(noisy_rows, columns = x.columns), pd.Series(labels, name = y.name)


# %%
# merge the noisy with the clean with keeping the clean as the majority
def train_model():
    x_aug, y_aug = make_noisy_copies(x, y, n_flipes=1, copies=30, seed=1)

    # Clean part: the correct table repeated 30 times, so correct answers stay the majority.
    x_clean = pd.concat([x] * 30, ignore_index=True)
    y_clean = pd.concat([y] * 30, ignore_index=True)

    # Training set = clean part + noisy part.
    x_train_aug = pd.concat([x_clean, x_aug], ignore_index=True)
    y_train_aug = pd.concat([y_clean, y_aug], ignore_index=True)

    real_tree = DecisionTreeClassifier(random_state=42)
    real_tree.fit(x_train_aug, y_train_aug)

    return real_tree, x_train_aug

# %%
noisy_tree, x_train_aug = train_model()
print("Training rows in the new mixed :", len(x_train_aug)) # 30 clean copies + 30 noisy copies = 60 × original dataset size

# %% [markdown]
# This noisy copies may handle the wrong answers problem but still have the same previos problem of treating the answer options like "I don't know" as No, and the rest as either Yes or No.

# %% [markdown]
# ---

# %% [markdown]
# ### <span style="color:rgb(70,130,180)">The game logic (beliefs and information gain)</span>
# ###### This part is what is actually used in the web_app via aki_model_version3

# %%

def update_beliefs(beliefs, table, column, answer_value, floor=FLOOR):
    match = 1 - (table[column] - answer_value).abs()    # 1 = agrees fully, 0 = contradicts fully | the 1 - the value of each row in that column - what the user answered
    match = match.clip(lower=floor)                     # never multiply by 0: mistakes stay recoverable | do not make any value below the floor; the user might answered wrong so do not wipe out its chances complletely
    new_beliefs = beliefs * match                       # at first it will be the unified value (1/ln(df)), we will use it and multiply it by the match to get the new beliefs
    return new_beliefs / new_beliefs.sum()              # rescale to sum to 1. | since their sum need to sum to 1, we need to normalise them | My system uses Bayesian-style updating. The only difference is the likelihood term, which is approximated using a similarity score (match) rather than learned or estimated probabilities.

# %%
# Calculates the entropy (uncertainty) of the current character belief distribution and returns a single entropy value. | 1 bit = one perfect yes/no question
# Beliefs represent the probability of each character being the correct answer. Entropy is calculated from these beliefs and measures the uncertainty in the current character distribution. More evenly distributed beliefs produce higher entropy, while concentrated beliefs produce lower entropy.

def belief_entropy(beliefs):
    """Entropy of a set of beliefs (in bits). 0 means we are sure."""

    p = np.asarray(beliefs, dtype=float)                # .asarray converts beliefs into a numy array because NumPy functions (np.sum, np.log2, etc.) work best on NumPy arrays. So converting first guarantees the calculations work consistently whether beliefs was: a list, a pandas Series, a NumPy array already
    p = p / p.sum()
    p = p[p > 0]                                        # log2(0) is not defined (-∞), so zeros are skipped
    return float(-(p * np.log2(p)).sum())               # convert to float for convenince, because it is simply easier to deal with. Ex.: returns 1.0 instead of np.float64(1.0)


# at first we used expected_gain (which was called once per column, 82 times per question), but it was too slow, so we replaced it by something more efficient
# For all questions simultaneously, it calculates:
# the probability of each outcome (e.g., p_yes or p_no), and the entropy of the remaining character belief distribution after that outcome.
# This is Vectorisation = operating on all columns/questions at once.
def side_entropies(weights):

    """Entropy of every column at once. weights: belief left on one side (rows x columns)."""
    totals = weights.sum(axis=0)
    p = np.divide(weights, totals, out=np.zeros_like(weights), where=totals > 0) # no division by 0 | or by using this instead, p = np.where(totals > 0, weights / totals, 0)
    logs = np.log2(p, out=np.zeros_like(p), where=p > 0)                         # no log2(0)
    return -(p * logs).sum(axis=0), totals



def best_next_question(beliefs, table, asked):
    """Calculates the expected information gain of every unasked question using the current character beliefs
        and returns the question with the highest gain and its gain value."""
    
    columns = list(table.columns)
    facts = table.to_numpy(dtype=float)                         # characters x questions | We convert from DataFrame -> nd-array because all later calculations are vectorised NumPy maths
    b = beliefs.to_numpy(dtype=float)
    b = b / b.sum()

    h_yes, p_yes = side_entropies(b[:, None] * facts)           # if the answer is Yes | p_yes is the probability that the answer to the question will be Yes
    h_no, p_no = side_entropies(b[:, None] * (1 - facts))       # if the answer is no
    gains = belief_entropy(b) - (p_yes * h_yes + p_no * h_no)

    for c in asked:
        gains[columns.index(c)] = -np.inf                       # never ask the same question twice | Information gain is theoretically never negative. However, already-asked questions are assigned −∞ so that np.argmax can never select them again, even if all remaining gains are 0. After many operations, a computer might actually produce -0.000000000000001, this tiny negative value is called floating-point rounding error. So, we make it -infinty just in case and to be in the safe side
    if np.isneginf(gains).all():                                # .all() returns True only if every element in the array is True (which means all questions have been visited); otherwise it returns False.
        return None, 0.0                                        # two values because the function should return two values otherwise (so even if someone clalled the function looking for best question and gain, there will be no error)

    best = int(np.argmax(gains))                                # from numpy.int64 to int, for clearity and consistency
    return columns[best], float(gains[best])


# %%
# instead of the run_belief_loop function; this way it is more suitable for web apps
# basically the loop for question --> answer | state (where are we now?) --> ask --> update --> stop check

def new_state(table):
    return {"beliefs": pd.Series(1 / len(table), index=table.index),    # index=table.index: Ensures that each belief value is associated with the correct row (character) in the table
            "history": [],                                              # questions and answers
            "rejected": [],                                             # wrong guesses
            "max_questions": 20,                                        # fixef at 20, but grows after each wrong guess
            "won": None}                                                # the character's name once guessed correctly


def choose_question(state):
    """Part 2 - ask: return the next column, or None if no useful question is left."""
    asked = [step["question"] for step in state["history"]]
    column, gain = best_next_question(state["beliefs"], x, asked)
    return column if (column is not None and gain >= 0.01) else None


# the "player" gives the answer, so we use this answer to update the beliefs and append the Q&A to the history
def give_answer(state, column, answer, floor=FLOOR):
    state["beliefs"] = update_beliefs(state["beliefs"], x, column, ANSWER_VALUES[answer], floor)
    state["history"].append({"question": column, "answer": answer})


def stop_reason(state, threshold=THRESHOLD):
    if state["beliefs"].max() >= threshold:
        return "confident enough"
    if len(state["history"]) >= state["max_questions"]:
        return "question limit reached"
    if choose_question(state) is None:
        return "nothing useful left to ask"
    return None


def reject_guess(state, extra_questions=EXTRA_QUESTIONS):
    """The guess was wrong: remove it and allow a few more questions."""
    best = state["beliefs"].idxmax()                                 # state["beliefs"] contains the current probabilities (beliefs) for all characters, idxmax() returns the index of the highest probability. So, best is the character the game just guessed (the one with the highes belief in my current state).
    state["rejected"].append(best)                                   # add that character to the rejected list
    beliefs = state["beliefs"].copy()                                # .copy() is just a safety measure to create an independent copy of the data before modifying it
    beliefs[best] = 0                                                # set the belief of that character to 0. This is what will make sure that the character will never be guessed again
    if beliefs.sum() > 0:                                            # which means there is some probability left to avoid dividing be zero in the next line
        state["beliefs"] = beliefs / beliefs.sum()                   # renormalise the probabilites to make then sum to 1 again
    state["max_questions"] = len(state["history"]) + extra_questions # increase the maximum number of questions after a wrong guess
    


def guess_chara(state, table):
    return table.loc[state["beliefs"].idxmax(), "name"] # locate the index with the highest belief at my current state and return its name


def top_guesses(state, table, k=3):
    best = state["beliefs"].sort_values(ascending=False).head(k)
    return list(zip(table.loc[best.index, "name"], best.round(3)))
