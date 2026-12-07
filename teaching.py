"""Short teacher talks with a model answer and an explanation of how it works."""
from dataclasses import dataclass

from curriculum import english, interview
from scenarios import SCENES


@dataclass(frozen=True)
class Teaching:
    title: str
    explanation: str
    example: str
    reason: str
    audio: str

    @property
    def visual(self):
        kind, number=self.audio.split('-')
        i=int(number)
        if kind=='conversation':
            rule,focus=SCENE_FOCUS[i]
        elif i<len(english):
            rule,focus=ENGLISH_FOCUS[i]
        else:
            j=i-len(english)
            rule=INTERVIEW_RULES[j]
            focus=self.example.split('. ')[-1] if '. ' in self.example else self.example.split(', ')[0]
        before,_,after=self.example.partition(focus)
        return rule,before,focus,after


ENGLISH_FOCUS = [
    ("Name the person, place or thing you mean.","sensor"),
    ("Use a short word to refer to someone you already named.","She"),
    ("Describe a thing by naming one of its qualities.","loose"),
    ("Join an action to its reason with “because”.","because"),
    ("Choose a verb that shows what someone does.","checks"),
    ("Use “at” for a clock time and “on” for a day.","at nine on Friday"),
    ("Give a location using a nearby object.","between the two cabinets"),
    ("Use the simple present for a routine.","every Monday"),
    ("Use “am”, “is” or “are” plus an -ing word for work happening now.","are reviewing"),
    ("Use “have” or “has” to connect a finished action to now.","have sent"),
    ("Use “have been” or “has been” for an activity that is still going on.","have been timing"),
    ("Use the past tense for work finished at a past time.","moved"),
    ("Use “was” or “were” plus an -ing word for an action already underway.","was checking"),
    ("Use “had” to show which past action happened first.","had ended"),
    ("Use “had been” to describe effort leading up to a past event.","had been observing"),
    ("Use “will” to make a promise about the future.","will confirm"),
    ("Use “will be” plus an -ing word for work underway at a future time.","will be presenting"),
    ("Use “will have” for work finished by a future deadline.","will have printed"),
    ("Use “will have been” to count how long an activity will have lasted.","will have been volunteering"),
    ("Choose a question word for the detail you need.","Which version"),
    ("Begin a polite request with “Could you”.","Could you"),
    ("Put the item first when its status matters most.","The pump was inspected"),
    ("Choose a word form that fits its job in the sentence.","successful"),
    ("Use a familiar phrase when its meaning will be clear to your listener.","keep everyone in the loop"),
]
SCENE_FOCUS={
    0:("Share one interest, then ask about the other person.","What do you enjoy making?"),
    19:("Ask for the time and place, then repeat both.","at ten by the workshop door"),
    7:("Give the steps in the order your listener needs them.","Then write your name"),
    9:("Repeat the item you want when an order changes.","one plate of poha"),
    24:("Name your own action and add one detail the listener can picture.","with blue tape"),
}
INTERVIEW_RULES=[
    "Connect your experience to the role you want.","Explain the problem, your action and the result.",
    "Show how an experience shaped your career choice.","Describe one habit that helped you learn.",
    "Say when you asked for help and what changed.","Explain how your team reached a decision.",
    "Connect feedback to a change you made.","Support a personal strength with an example.",
    "Say what you prioritised and why.","Own the delay and give a recovery plan.",
    "Describe how you invited someone to contribute.","Pair your learning goal with a first step.",
    "Start with a familiar comparison.","Separate what you knew from what could wait.",
    "Explain how you used the time available.","Name the moment when others needed an update.",
    "Show which observation changed your mind.","Name the unfinished work and its next owner.",
    "Describe how you took on a new responsibility.","Give an example of what helps you work well.",
    "Name the conflict before asking for a priority.","Explain how you would check an estimate.",
    "Connect a small change to its benefit.","Give a first step towards your next responsibility.",
    "Show how you kept a promise.","Explain what you changed on your second attempt.",
    "Ask about the work and the support you would receive.","Separate completed work from the next check.",
    "Name the missing detail and who will confirm it.",
]


ENGLISH_NOTES = [
    "Technician names the person. Sensor names the object that person handled.",
    "She points back to Mira. We know who shared the results without hearing her name twice.",
    "Loose tells us which cable needed attention.",
    "Because connects the action to its reason. The different readings explain the second check.",
    "Checks tells us the action. One leader does it, so check takes an s.",
    "At nine gives the clock time. On Friday gives the day.",
    "Between works because the two cabinets mark the sides of the space.",
    "Every Monday signals a routine. Assigns tells us what one coordinator does regularly.",
    "Are reviewing tells us the work is happening as the speaker talks.",
    "Have sent describes a finished action. The drawing is available to review now.",
    "Have been timing shows the activity is still going. Since lunch gives its starting point.",
    "Yesterday places the move in a finished period. Moved tells us what happened then.",
    "Was checking sets the scene. The call came during that activity.",
    "Had ended puts the end of the review before the speaker joined it.",
    "Had been observing describes the activity. For an hour measures it up to the end of the shift.",
    "Will confirm makes a promise. After lunch tells the listener when to expect the answer.",
    "At noon points to a future moment. Will be presenting describes the activity in progress then.",
    "By Thursday sets the deadline. Will have printed tells us the labels will be ready by then.",
    "June is the future checkpoint. For a year measures the time spent volunteering by that point.",
    "Which asks the listener to choose one version. Adding the client explains why the choice matters.",
    "Could you makes the request polite. Repeat tells the listener exactly what to do.",
    "The first sentence starts with Maya to show who did the work. The second starts with the pump to report its status.",
    "Successful describes the repair. Success names the outcome in the next sentence.",
    "In the loop means receiving updates. Here the speaker wants colleagues to hear about the move.",
]

# Each coaching point is paired with an actual answer to that chapter's prompt.
INTERVIEW_MODELS = [
    ("I’m a final-year electrical student. On our lab team I tracked faults in a shared log. I’d like a maintenance role where I can develop that habit.", "The log connects a real experience to the role the student wants."),
    ("Students were queuing for tools. I added a return-time column to our sign-out sheet. The next group could see when a tool would be free.", "The queue is the problem, the new column is the student's action, and the last sentence shows who benefited."),
    ("I tried both design and field work during my placement. I enjoyed finding faults on site, so I’m applying for service roles.", "Two experiences explain how the student made a choice."),
    ("I struggled to read assembly drawings. I traced one part each evening and asked my partner to check it. By Friday I could follow the whole assembly.", "The daily action shows how the student learned."),
    ("Two test runs gave different readings. Before booking another lab slot, I asked my mentor to watch my setup. She spotted a loose clamp.", "The speaker identifies the moment help was needed and what changed."),
    ("We disagreed about our demo order. I asked both presenters to try their opening with a classmate. We chose the one she understood.", "A small trial gave both teammates a fair way to decide."),
    ("My supervisor said my updates hid the deadline. I started putting the due date in the first sentence. She could plan the next shift faster.", "The answer connects feedback to a visible change."),
    ("My partner would say I kept our trials organised. I numbered each sample and logged who tested it, so we could trace an unusual result.", "Numbering samples gives the listener evidence for the claim."),
    ("The report and lab booking were due together. I booked the only open slot first, then asked my partner to review the report while I finished the figures.", "The scarce slot explains the order of the two decisions."),
    ("I promised the drawings by noon and missed it. I told the workshop lead at twelve, sent the finished sheets, and agreed a time for the last one.", "The speaker takes responsibility and gives a recovery plan."),
    ("One teammate rarely spoke during reviews. I sent the questions a day early and asked her to explain one finding. Her observation changed our test plan.", "The invitation is specific and the result shows why it mattered."),
    ("In my first month I’d like to learn how your team handles shift changes. I’d shadow a handover, then ask the lead to review my first set of notes.", "A learning goal is paired with a practical first step."),
    ("I described our booking tool as a shared calendar for lab benches. Then I showed a new student how to reserve one bench and asked her to try it.", "A familiar comparison comes before a concrete demonstration."),
    ("We knew the room size but not the visitor count. I ordered reusable signs first and left the chair order open until registration closed.", "The speaker separates what was known from what could wait."),
    ("When our delivery slipped, I moved the rehearsal ahead of assembly. We practised the handover with an empty case and fitted the parts the next day.", "The change uses the time that was still available."),
    ("I raise a concern as soon as it affects someone else's next step. When a measurement was missing, I flagged it before the machinist started cutting.", "One example shows the rule in action."),
    ("I thought the form needed more fields. After watching three students abandon it halfway, I removed two questions and tested it again.", "The observation explains why the speaker changed their mind."),
    ("At handover I name what is ready, what is pending, and who owns the next check. Yesterday I asked the next operator to repeat the remaining check.", "A short confirmation closes the handover."),
    ("I joined as a presenter but our recorder fell ill. I took meeting notes, marked each decision with an owner, and sent the list before the next session.", "The speaker names the new responsibility and how they carried it out."),
    ("I do my best work when the goal is clear and I can ask questions early. In our lab group a five-minute morning check helped me work independently afterwards.", "A real routine explains the preference."),
    ("I would repeat both requests to the leads, explain that they need the same rig, and ask them to agree which test should go first.", "Naming the shared rig makes the conflict concrete."),
    ("I’d show which steps my estimate includes. If the reviewer has faster trial data, I’d use it to update the estimate and share the new date.", "The speaker explains how evidence can change the estimate."),
    ("I added a photo of the correct tool layout to the cupboard door. New students could put tools back without waiting for the lab assistant.", "A small change has a clear benefit for someone else."),
    ("I’d like to lead a short design review. I can start by preparing the agenda and asking our lead for feedback after I chair one discussion.", "The next step makes the ambition achievable."),
    ("On my first shift I asked how the team shared updates. I agreed to send my readings by four and did that each day. People began using my notes in handover.", "A repeated, observable habit supports the claim about trust."),
    ("Our first demo ran over time. I timed each section, cut a repeated slide and rehearsed again. I learned to test the talk as well as the product.", "The lesson follows from a real change to the second attempt."),
    ("What would a graduate own by the end of the first month, and who would review that work with them?", "The question helps the student understand both responsibility and support."),
    ("The demo is now on Friday. The sign-in screen is ready. I’ll check the export with our tester this afternoon and send you an update by four.", "The update separates finished work from a check that still needs an owner and time."),
    ("The gauge reading is missing from the note. I’ll ask the outgoing operator which gauge was used, then confirm the reading with our shift lead before handover.", "The speaker names the missing detail and who can confirm it."),
]

SCENE_MODELS = {
    0: ("Start with your name. Share one interest that gives the other person something to ask about.", "Hi, I’m Leela. I like drawing machines. What do you enjoy making?", "The interest gives your classmate an easy way to continue."),
    19: ("Ask separately about time and place. Repeat both details before you pass the message on.", "When does the tour start? Where do we meet? Thanks, I’ll see you at ten by the workshop door.", "The last sentence checks both details in one message."),
    7: ("Give one instruction at a time. Start with an action and put the steps in the order the listener needs.", "First show your pass at reception. Then write your name on the visitor sheet.", "Show and write tell the visitor what to do. First and then give the order."),
    9: ("Order one item politely. If it is sold out, say clearly whether you want the alternative.", "Could I have a sandwich? Oh, there’s only poha today? Yes, one plate of poha, please.", "Repeating the alternative makes the final order clear."),
    24: ("Tell the recruiter what kind of work interests you. For a project question, say what you personally did and add one detail the listener can picture.", "I marked the loose connectors with blue tape so the next shift could find them.", "Marked is the student's own action. Blue tape gives the listener a specific detail."),
}


def chapter(kind, i):
    if kind=="conversation":
        return Teaching(SCENES[i].title,*SCENE_MODELS[i],f"conversation-{i}")
    if i<len(english):
        name, explanation, example, *_=english[i]
        return Teaching(name,explanation,example,ENGLISH_NOTES[i],f"lesson-{i}")
    j=i-len(english)
    name, explanation, prompts=interview[j]
    if 2<=j<27:
        explanation=f"Consider this question: {prompts[0]} Give a direct answer and add a detail from your own experience."
    return Teaching(name,explanation,*INTERVIEW_MODELS[j],f"lesson-{i}")
