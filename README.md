**Course:** Machine Learning Lab (DAI311) · **Project:** Simple Akinator-Style Guessing Game · **Date:** 11th of December 2026

# Simple Akinator-Style Guessing Game

An interactive web-game that guesses the player's character using a dynamic question-answer loop. The game reveals its guess whenever it reaches a high confidence, maximum number of questions, or when there is nothing useful more to ask. If the guess was wrong, the game will continue asking questions untill it guesses it right or tried every character in the dataset and it was non of them.

> **Just want to play?** Go to [Try it yourself](#8-try-it-yourself).

---

## Contents

1. [The idea](#1-the-idea)
2. [The dataset and questions dictionary](#2-the-dataset-and-questions-dictionary)
3. [How the game thinks](#3-how-the-game-thinks)
4. [Unknown values](#4-unknown-values)
5. [Does it work?](#6-does-it-work)
6. [Some limitations and future work](#7-some-limitations-and-future-work)
7. [Try it yourself](#8-try-it-yourself)
8. [Authors and references](#9-authors-and-references)

---

## 1. The idea

**The problem:** The game has to guess what charater the player is thinking about from the following answer options: Yes, No, Probably Yes, Probably not, and I don't know. The problem is, the user may be 100% confident for a specific answer and still be wrong. So, the game should be robust enough to one or two wrong answers.

**The goal:** Guess the character with the minimum number of questions as possible and minimum wrong guesses (preferably none), handling wrong player answers, and dealing with answers that is not Yes or No, like I don't know or probably Yes/No.

**The approach in short:** The game starts with giving each and every character an equal belief at first, as it can be any one of them. Then, it asks the question with the highest split (information gain), one that has not been asked just yes, to remove the most uncertainty. After that, the beliefs will get updated based on the player's answer, with a minimum belief so that no character is fully removed from the guess candidates. If the guess was wrong, the wrong predicted character will be removed (belief = 0), and the game will keep asking till it reaches a reason to stop. It will continue this loop until it guesses correctly or the character was never in the dataset.

**Why not a normal classifier:** Because a normal Decision Tree Classifier, which is the best to demonstrate this project conceptually and visually, cannot handle more than Yes/No answers. For example, it will treat "I don't know", which is equal to 0.5, as a value that is less than or equal to the condition (<= 0.5), which mean nothing differs from the No case.

---

## 2. The dataset and questions dictionary

- **File name:** akinator_dataset_v3.csv.
- **Size:** 502 characters × 83 facts (features).
- **Characters from:** anime (533 character), movies (90 character), and TV series (57 character).
- **Values of the entries (cells):** 1, 0, and few 0.5 (within 2 characters only).
- **Source of the dataset and how it was built:** Using Claude AI, it generated the characters that it was 100% confident about its informations, and then was checked by the author (me). The checking was throughout playing for few characters (~ 10) from each media to check if the game would guess it correctly; otherwise check the specific row and compare it with official sources data.
- **Questions:** The questions_for_v3.py was created using Claude AI to ensure more natural and readable questions instead of something like can_fly.
- **Quality checks:** The dataset has no missing values nor exact duplicates, but it has near-identical charaters (with only one different fact). Moreover, the dataset contains few "unknown" cells represented by 0.5.

**Example row:** Monkey D. Luffy: 20 of 82 facts are Yes:
medium_anime, animated_or_drawn, male, human, protagonist, comedy_role, superpowers_or_magic, hand_to_hand_fighter, criminal_or_outlaw, pirate, orphan, team_captain, hair_black, eyes_black_or_grey, visible_scar, signature_hat, fictional_world, leader_or_boss, released_before_2000, supernatural_story.

---

## 3. How the game thinks

### Step 1: Before the first question (beliefs)
**Idea:** Each character share the same belief (1/ln(table)).
**In the code:** new_state (initialises and returns a new game state. It creates the data structures required for the game, such as the initial beliefs, question history, etc., so that a new game can start from a clean state).
**Why this way:** It only make sense to know nothing at the start; as the plyer did not gave us any information just yet. We cannot be biased for some characters (in my point of view).
**Alternative:** We could have give the famous characters higher initial beliefes, but that would need a popularity score, which can be get through experience (many people should play the game first).

### Step 2: Choosing a question (information gain)
**Idea:** The game starts by calculating which question will reduce the uncertainty the most, which will always be the same for this project. After that first question, and based on the player's answer, the next question will be chosen in the same manner, and one that has not been asked before.
**In the code:** choose_question --> best_next_question (compute the information gain of every question) --> side_entropies (measure the uncertainty remaining after each possible answer) and belief_entropy (measures the current uncertainty of the beliefs).
**Why this way:** It allows us to minimise the number of questions needed based on the user's answers.
**Alternative:** We could have made the questions appear in a random order but that would be meaningless.

### Step 3: After the answer (updating the beliefs)
**Idea:** After recieving an answer from the player, the game will update the bleiefs of all remaining characters by multiplying the belief by how much it matches the answer. If the match is 0 (contradicts), the belief will never be 0; because we set a floor of a value of 0.10, meaning a charcter will still have a chance to recover and be the guess even after a wrong answer. In the end, the new beliefs will be normalised to add up to 1 (probabilities).
**In the code:** give_answer --> update_beliefs
**Why this way:** We can change the floor to be something else, but trying different floors showed that 0.10 gives a higher accuracy with a wrong answer.
**Alternative:** If we are using and decision tree, and if we do not care about the next best question based on the player's answer, than we can use a method called soft walk as an alternative. It traverses both branches of a decision tree according to the certainty of the user's answers. If an answer is uncertain (e.g., "Probably" or "I don't know"), the algorithm splits the current weight between the Yes and No branches instead of choosing only one path. The weight represents how strongly the current answers support a path through the tree. As the traversal continues, these weights are accumulated to produce a probability score for each character. However, the algorithm is limited to the questions and paths already defined by the trained tree and cannot dynamically select the next best question.

### Step 4: When to stop and guess
**Idea:** After each answer is made, the game checks the if it should stop asking. It will stop if a character's belief reaches .90, if it reaches the limit of the number of questions (20 question), or if there is nothing useful more to ask. Then, it guesses the character with the highest belief.
**In the code:** stop_reasons --> guess_chara
**Why this way:** These reasons are all what can be thinked about. Otherwise, regarding the threshold, it can be changed to another value but after trying various ones, this was the one that gave the highest accuracy in a case of wrong answer.

### Step 5: If the guess is wrong
**Idea:** If the game guessed the character wrong, that character's belief will be assigned to 0, meaning it will never be guessed again. Then, the other beliefs will get normalised and the max number of questions will be increased by 5 more extra questions.
**In the code:** reject_guess (In the web_app.py, the "No, wrong" button calls it).
**Why this way:** So the game never gives up, and hopefully find the character at the end even with a wrong answer.
**Alternative:** We could let the game have a record of the top k beliefs at a certain state, so it can give those k guesses sequentially without asking a question between them. But that would be preposterous and meaningless; I mean if that is the case, why not just do guess all characters one-by-one this way? However, this might actually be okay if the dataset is too big and it was only for top 2 or 3 characters.

### The settings (hyperparameters)
| Setting | Value | Meaning |
|---|---|---|---|
| `FLOOR` | 0.10 | the minimum value a character's belief can get even after a wrong answer|
| `THRESHOLD` | 0.90 | the belief should be at least >= 0.90 to make a guess |
| `MAX_QUESTIONS` | 20 | the question limit before the first guess |
| `EXTRA_QUESTIONS` | 5 | extra questions after a wrong guess |
| `MIN_GAIN` | 0.01 | the minimum information gain to consider a question worthy of asking |

---

## 4. Unknown values

**The problem:** Some facts about some characters are not confirmed officially by their creators, so they are simply unknown. For example, the creator of Attack on Titan did not reveal Hange's true gender, which can be a huge trap for most of the fans. (I, myself, thought Hange was a she!)
**How they are stored:** In this project, we stored such values as 0.5, and check if the game can actually guess it.
**What they do in the game:** The value of an unknown fact will not be a strong reason to make a character's belief stronger or weaker, since it will always be from 0.5 to 1.0 whatever answer the player chooses.
**When they become a problem:** When the number of unknown values increases, this will be problematic. After all, the effect it gives for a belief is moderate. Hence, a large amount of such values will reduce the amount of useful information we can get from a question. Moreover, the game will have hard time guessing the character so the number of questions to be asked will increase until it reaches reason to stop.

---

## 5. Does it work?

### How it was tested
With a perfect answers, all three models work (clean tree, mixed tree, and belief-based). However, being human means we make mistakes. With wrong 1 or 2 answers, the belief-based always win with a high margin. Although with 2 I don't know answers the accuracy of both trees rise, it is still no match for the belief-based game.

---

## 7. Some limitations and future work

- Data: the dataset must be verified. Otherwise, it can lead to a wrong guess. However, even for such a small dataset, it takes a lot of time and effort. If this was a real business, I would hire someone for data collection.

- Evaluation: the evaluation uses random mistakes; but in reality, when the questions are unclear or subjective, the players might actually make more predictible mistaked. For example, if you are thinking about Yagami Light, and the question was "Is this character evil?", some people might answer Yes, some Probably (Yes/No), and some No. This could be enhanced when more people play this game, so we can record their most common mistakes and add it in the evaluation, instead of random mistakes.

- App: when the player try our game, and end up with all guesses wrong (all characters have been visited), this mean the character is not in our dataset in the first place. So, instead of adding manually, we can actually make the user tell us the character's name via "add the character" button (the feature can be taken from the player's game record and then manually checked), so we can add it later on to our dataset.

---

## 8. Try it yourself
### What you need to do to play the game:

1. Copy all files (except DAI311_Fable_Studies and aki_model_version3 notebook) into one folder, all togather.
2. Install python 3.13.9 or newer, if you don't have it already.

Chech your python version:
```bash
python --version
```
3. Install the needed libraries, if you don't have them.

Install libraries:
```bash
pip install pandas numpy scikit-learn streamlit matplotlib
```
4. Open your terminal inside the folder you made (in VS Code terminal, for example)
5. Run the game.

```bash
streamlit run web_app.py
```
6. Enjoy the game.


### Files
```
DAI311_Project_Finale/
├── README.md                    -> For details on the project, the logic behind it, and how to try it
├── web_app.py                   -> The actual game that appeares on the screen with all the interactive details
├── aki_model.py                 -> The logic behind the app
├── aki_model.ipynb              -> The experiments notebook, for justification and evaluation
├── questions_for_v3.py          -> The readable questions used for each and every feature
├── akinator_dataset_v3.csv      -> The dataset with 502 characters and 82 features (facts)
```

---

## 9. Authors and references
**Authors:** Haneen Albusaili – Creator – [Han-Alb](github link)

**References:**
- Self Study Notebooks: [DAI311 Fable Studies](\DAI311_Fable_Studies)
- Libraries: pandas, NumPy, scikit-learn, and Streamlit
- Dataset Source: ClaudeAI