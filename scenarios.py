"""Campus conversations keyed to the existing diagnostic placement topics."""
from dataclasses import dataclass
import re

def personal_action(answer):
    verbs = ("checked|measured|revised|designed|wrote|fixed|compared|presented|scheduled|interviewed|"
             "built|tested|implemented|created|documented|debugged|assembled|calibrated|analysed|analyzed|"
             "reviewed|prepared|updated|organised|organized|repaired|installed|developed|collected|"
             "drew|fabricated|calculated|mapped|recorded|edited|trained|coordinated|led|automated|"
             "verified|reduced|identified|diagnosed|programmed|simulated|modeled|modelled|translated|"
             "improved|delivered|deployed|refactored|integrated|soldered|machined|inspected|researched")
    for match in re.finditer(r"\bi(?: personally| independently| also)? ("+verbs+r")\s+([^.!?;,]+)",answer.lower()):
        detail=re.split(r"\b(?:and|but|because|before|after|when|while|during|for|with)\b",match[2])[0]
        generic=set("a an the my our their it this that them those these some all everything anything something nothing thing things stuff work project task tasks part lot very well hard together team myself on at out in to of by not really".split())
        if any(word not in generic for word in re.findall(r"[a-z]+",detail)):
            return True
    return False


@dataclass(frozen=True)
class Turn:
    line: str
    prompt: str
    hint: str
    accomplishment: str
    # Each pattern identifies one communication goal in the student's transcript.
    goals: tuple = ()
    options: tuple = ()
    accepted: tuple = ()


@dataclass(frozen=True)
class Scene:
    slug: str
    title: str
    setting: str
    speaker: str
    initials: str
    turns: tuple


SCENES = {
    0: Scene("classmate", "Meet a classmate", "Outside the project lab", "Asha · Classmate", "AS", (
        Turn("Hi, I'm Asha. I just joined the project group. What's your name?",
             "Introduce yourself by name.", "Try “Hi, my name is …” and add your name.",
             "You introduced yourself to a new teammate.", (r"\b(i am|i'm|im|my name is|my name's|call me|this is)\s+\w+",)),
        Turn("Nice to meet you! I enjoy building things. What do you enjoy doing?",
             "Tell Asha one interest you could talk about together.", "Try “I enjoy …” and name an activity.",
             "You shared an interest to keep the conversation going.", (r"\b(like|love|enjoy|into|interested in|hobby is|keen on)\s+\w+",)),
        Turn("I'm going to the lab after lunch. Want to join me?",
             "Choose a friendly way to answer the invitation.", "Respond to the invitation by accepting or suggesting another time.",
             "You responded to an invitation.", options=("Yes, see you there after lunch!", "I can't today. Could we go tomorrow?", "The lab has four tables."), accepted=(0,1)),
    )),
    19: Scene("event", "Find a campus event", "Robotics open day", "Dev · Event volunteer", "DV", (
        Turn("Hi! Are you coming to the robotics open day?", "Ask Dev what time the event starts and where to meet.",
             "Ask about both details. Try “When does it start, and where should we meet?”",
             "You asked for the time and meeting place.",
             (r"\b(when|what time|timing|start time|time and|time.*place|time.*venue)\b",r"\b(where|venue|location|place|which (room|hall|building))\b")),
        Turn("We start at half past two this afternoon. Meet us at the library entrance.",
             "Which reminder would get you there on time?", "Listen again for the half hour and the entrance Dev names.",
             "You picked out the time and place from Dev’s reply.",
             options=("2:00 pm · Library entrance","2:30 pm · Library entrance","2:30 pm · Lab entrance"), accepted=(1,)),
        Turn("Great! Can you pass the details to your lab partner?", "Leave your partner a short message with the time and place.",
             "Include half past two and the library entrance in your message.",
             "You passed the correct meeting details to your partner.",
             (r"\b(2[.: ]30|14[:.]30|two thirty|half (past )?(two|2))\b", r"\blibrary\b",r"\b(entrance|entry|gate|door|front|outside)\b")),
    )),
    7: Scene("task", "Explain a familiar task", "Lab equipment desk", "Nila · New student", "NL", (
        Turn("I've never borrowed a lab kit. I have my student card. What do I do first?",
             "Tell Nila to show her student card at the desk.", "Start with an action such as “Show your student card to the assistant.”",
             "You gave a clear first instruction.", (r"\b(show|present|give|take|bring|hand|scan|swipe|use)\b",r"\b(id|card|identification)\b")),
        Turn("Done! The assistant gave me the kit and pointed to a register. What comes next?",
             "Explain how to sign the kit out in the register.", "Tell Nila to sign, write her name, or record the loan.",
             "You explained the next step at the equipment desk.", (r"\b(sign|enter|record|log|write|fill)\b",)),
        Turn("So I can take the kit home and sign it out tomorrow?",
             "Clear up the misunderstanding.", "Nila needs to record the loan before leaving.",
             "You corrected a misunderstanding about the order of steps.",
             options=("Yes, take it home first.","Sign it out now, then take it with you.","Bring your card tomorrow."),accepted=(1,)),
    )),
    9: Scene("canteen", "Order at the canteen", "Campus lunch counter", "Ravi · Counter staff", "RV", (
        Turn("Hello! What would you like for lunch?", "Order a masala dosa at the counter.",
             "Name the dish you want. Try “Could I have a masala dosa, please?”",
             "You placed your lunch order.",(r"\bdos[ae]i?\b",)),
        Turn("Sorry, the masala dosa has sold out. We have idli instead. Would you like that?",
             "Accept the alternative or politely decline.", "Reply to Ravi’s offer directly.",
             "You handled a sold-out item.",options=("Yes, I'll have idli instead, please.","No, thanks. I'll skip lunch here today.","When does the library open?"),accepted=(0,1)),
        Turn("One plate of idli, then. Would you like it packed or on a plate?",
             "Tell Ravi whether you'll eat here or take the food away.", "Try “On a plate, please” or “Please pack it to go.”",
             "You confirmed how you wanted your order served.", (r"\b(pack\w*|plate|here|takeaway|take away|takeout|to go|dine in|parcel)\b",)),
    )),
    24: Scene("recruiter", "Meet a recruiter", "Campus placement desk", "Mira · Recruiter", "MR", (
        Turn("Welcome to the placement desk. What kind of graduate role interests you?",
             "Introduce your career interest in a sentence.", "Name a role, field or kind of work you would like to try.",
             "You told a recruiter what work interests you.", (r"\b(role|engineer\w*|develop\w*|design\w*|technician|analyst|software|mechanical|electrical|civil|manufactur\w*|quality|production|maintenance|testing|research|operations|support|data|it|construction|hardware|programming|coding|electronics|automation|consult\w*|manag\w*)\b",)),
        Turn("Tell me one thing you personally did in a project or placement.",
             "Describe your contribution using “I” and a specific action.", "For example, “I checked the drawings before our workshop review.”",
             "You distinguished your contribution from the team’s work.", (r"\bi\s+\w+",)),
        Turn("Before we finish, what would you like to know about the role?",
             "Choose a question that will help you understand the job.", "Ask about the work or the people you would learn from.",
             "You asked a relevant follow-up about the role.",options=("What would I work on in the first month?","Who would guide me during training?","What time does the canteen shut?"),accepted=(0,1)),
    )),
}
DECLINED = Turn("Of course. Thanks for letting me know. Have a good afternoon!",
                "Close the conversation politely.", "A short thank-you or goodbye is enough.",
                "You declined the alternative and closed the conversation politely.",
                (r"\b(thanks?|thank you|bye|goodbye|you too|have a (good|nice)|see you)\b",))


def scene_turn(scene, index, answers):
    if scene.slug=="canteen" and index==2 and answers[1]["answer"]==scene.turns[1].options[1]:
        return DECLINED
    return scene.turns[index]


def understood(turn, answer):
    if turn is SCENES[24].turns[1]:
        return personal_action(answer)
    if turn.options:
        return answer in [turn.options[i] for i in turn.accepted]
    normal=" ".join(answer.lower().replace("’","'").split())
    return all(re.search(goal,normal) for goal in turn.goals)
