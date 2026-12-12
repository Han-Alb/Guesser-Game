"""
Questions for akinator_dataset_v3.csv - one question per feature column (all 82), in the same order as the CSV.
The comment after each question is the rule used to fill that column (1 = yes, 0 = no).
Use: from questions_500 import QUESTIONS
"""

QUESTIONS = {
    "medium_anime": "Is your character from an anime?",
    "medium_movie": "Is your character from a movie?",
    "medium_tv_series": "Is your character from a TV series?",
    "animated_or_drawn": "Is your character animated or drawn (not live-action)?",  # rule: Anime, cartoons and animated films = 1; live-action = 0.
    "male": "Is your character male?",  # rule: Male = 1.
    "human": "Is your character a (fully) human?",  # rule: Fully human = 1. Half-demons, vampires, robots, animals, gods, aliens = 0.
    "adult": "Is your character an adult (18+) for most of the story?",  # rule: 18 or older for most of the story.
    "child": "Is your character a young child (under about 13)?",  # rule: Under ~13 for most of the story. Teens are neither child nor adult.
    "protagonist": "Is your character the main character (or one of the main leads)?",  # rule: The lead, or a co-lead when the story has no single lead.
    "villain": "Is your character a villain or antagonist?",  # rule: Acts as a villain/antagonist for most of their appearances.
    "comedy_role": "Is your character mostly a funny or comic character?",  # rule: Mainly comic relief / played for laughs.
    "superpowers_or_magic": "Does your character have superpowers, magic or supernatural abilities?",  # rule: Innate or learned supernatural powers (magic, chakra, Nen, quirks, Devil Fruits...). Technology and objects do not count.
    "can_fly": "Can your character fly?",  # rule: Can fly by themselves (wings, powers, magic).
    "uses_sword": "Does your character fight with a sword or blade?",  # rule: Sword, katana, dagger or knife as a main weapon.
    "uses_gun": "Does your character use a gun?",  # rule: Guns as a main weapon.
    "uses_bow": "Does your character use a bow and arrows?",  # rule: Bow as a main weapon.
    "hand_to_hand_fighter": "Does your character mainly fight with their fists or kicks?",  # rule: Martial arts, boxing, brawling as the main fighting style.
    "vampire": "Is your character a vampire?",
    "demon_or_devil": "Is your character a demon or devil?",
    "animal_or_creature": "Is your character an animal or non-human creature?",  # rule: Animals, monsters, mascots, non-humanoid beings.
    "robot_or_cyborg": "Is your character a robot, android or cyborg?",
    "student": "Is your character a student for most of the story?",  # rule: Attends a school/academy/university for most of the story.
    "royalty_or_noble": "Is your character royalty or from a noble family?",  # rule: King, queen, prince(ss), emperor, lord, noble family.
    "detective_or_investigator": "Is your character a detective, investigator or spy?",
    "genius_or_scientist": "Is your character a genius, scientist or inventor?",  # rule: Known first of all for exceptional intelligence or science.
    "soldier_or_knight": "Is your character a soldier, knight or part of an army?",
    "criminal_or_outlaw": "Is your character a criminal or outlaw (pirate, thief, gangster, assassin)?",
    "pirate": "Is your character a pirate?",
    "ninja": "Is your character a ninja?",
    "police_or_lawyer": "Does your character work in police, FBI or law (lawyer, prosecutor)?",
    "doctor_or_healer": "Is your character a doctor, nurse, pharmacist or healer?",
    "teacher_or_mentor": "Is your character a teacher or mentor to others?",
    "servant_or_maid": "Is your character a servant, maid or butler?",
    "performer": "Is your character a performer (singer, actor, idol, musician)?",
    "rich": "Is your character rich or wealthy?",  # rule: Notably wealthy for most of the story.
    "orphan": "Did your character grow up without both parents?",  # rule: Both parents dead or absent while growing up.
    "athlete": "Is your character an athlete or sports player?",
    "plays_soccer": "Does your character play soccer (football)?",
    "plays_tennis": "Does your character play tennis?",
    "plays_basketball": "Does your character play basketball?",
    "boxer": "Is your character a boxer?",
    "team_captain": "Is your character the captain of a team?",  # rule: Captain of a sports team (or ship/crew captain).
    "goalkeeper": "Is your character a goalkeeper?",  # rule: Every position they play for a big part of the story (positions can change).
    "forward_striker": "Does your character play as a forward/striker?",  # rule: Every position they play for a big part of the story (positions can change).
    "midfielder": "Does your character play as a midfielder?",  # rule: Every position they play for a big part of the story (positions can change).
    "defender": "Does your character play as a defender?",  # rule: Every position they play for a big part of the story (positions can change).
    "hair_black": "Does your character have black hair?",  # rule: Black or very dark (incl. dark navy that reads as black).
    "hair_brown": "Does your character have brown hair?",
    "hair_blonde": "Does your character have blonde/yellow hair?",
    "hair_red_or_orange": "Does your character have red or orange hair?",
    "hair_pink": "Does your character have pink hair?",
    "hair_blue": "Does your character have blue hair?",
    "hair_green": "Does your character have green hair?",
    "hair_purple": "Does your character have purple hair?",
    "hair_white_silver_grey": "Does your character have white, silver or grey hair?",
    "long_hair": "Does your character have long hair (past the shoulders)?",
    "bald": "Is your character bald?",
    "eyes_black_or_grey": "Does your character have black or grey eyes?",
    "eyes_brown": "Does your character have brown eyes?",
    "eyes_blue": "Does your character have blue eyes?",
    "eyes_green": "Does your character have green eyes?",
    "eyes_red": "Does your character have red eyes?",
    "eyes_gold_or_yellow": "Does your character have gold, amber or yellow eyes?",
    "eyes_purple": "Does your character have purple eyes?",
    "wears_glasses": "Does your character wear glasses?",  # rule: Glasses or sunglasses as part of the usual look.
    "visible_scar": "Does your character have a noticeable scar?",
    "signature_hat": "Is your character known for wearing a hat?",
    "mask_or_helmet": "Does your character wear a mask, helmet or face covering?",
    "facial_hair": "Does your character have a beard or moustache?",
    "fictional_world": "Does your character's story take place in an invented world (not real Earth)?",  # rule: Invented world/kingdom, with or without magic.
    "sci_fi_setting": "Is your character's story science fiction (space, future, advanced tech)?",
    "historical_setting": "Is your character's story set in Earth's past (before ~1950)?",
    "school_setting": "Does much of your character's story take place at a school?",
    "romance_story": "Is romance a major part of your character's story?",
    "horror_story": "Is your character's story horror (monsters, zombies, supernatural terror)?",
    "sports_story": "Is your character's story about sports?",
    "leader_or_boss": "Is your character a leader or boss (of a group, team, company, country)?",  # rule: Leads a group, crew, organisation, company, team or country for most of the story.
    "released_before_2000": "Was your character's show/film first released before 2000?",  # rule: Year the original anime/film/series first came out.
    "released_2015_or_later": "Was your character's show/film first released in 2015 or later?",  # rule: Year the original anime/film/series first came out.
    "crime_story": "Is your character's story about crime, police or detectives?",  # rule: Main genre of the show/film.
    "supernatural_story": "Does your character's story contain magic, powers or supernatural beings?",  # rule: True for the whole show/film, even for characters without powers.
    "game_or_leveling_world": "Does your character's story involve a game world or leveling system?",
}

# Safety check: every feature column has a question and vice versa
if __name__ == "__main__":
    import pandas as pd
    cols = [c for c in pd.read_csv("akinator_dataset_v3.csv").columns if c != "name"]
    print("missing:", [c for c in cols if c not in QUESTIONS])
    print("extra:", [q for q in QUESTIONS if q not in cols])
    print(len(QUESTIONS), "questions")
