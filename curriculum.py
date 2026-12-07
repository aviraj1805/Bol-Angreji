"""Original lessons. Each tuple contains the explanation, example, exercise and transfer task."""
english = [
("Noun", "Give the listener a name for the person, object or idea you mean. A precise noun makes a handover easier to follow.", "The technician labelled the sensor.", "Which word names the object being labelled?", "sensor", "labelled", "Name two objects on your desk and tell a partner who uses each one."),
("Pronoun", "Once the listener knows the noun, use a pronoun to refer back to it. Make the reference clear when two people are involved.", "Mira tested the app. She shared the results.", "Which word can replace Mira in the second sentence?", "She", "They both", "Introduce a teammate by name, then describe their contribution using a pronoun."),
("Adjective", "Place a descriptive word before a noun or after a linking verb to show a quality that matters.", "The loose cable caused a delay.", "Choose a description: The new display looks ___.", "clear", "clearly", "Describe a useful improvement to a workshop or app with two adjectives."),
("Conjunction", "Join ideas with a word that tells your listener how they relate. Because gives a reason. Although introduces a contrast.", "We repeated the check because the readings differed.", "We submitted on time ___ the printer failed.", "although", "because of", "Explain one change to your project and give its reason."),
("Verbs", "Use an action verb to tell the listener what someone actually did. Match a present-tense verb to its subject.", "The team leader checks the log.", "Each trainee ___ the shift notes.", "reads", "read", "Explain three things a trainee does during a shift."),
("Preposition of Time", "Use at for a clock time, on for a day, and in for a month or a longer period.", "The review starts at nine on Friday.", "The internship begins ___ July.", "in", "on", "Tell your partner the day and time of your next lab."),
("Preposition of Place", "Locate an object relative to a reference point your listener can find.", "The spare key is between the two cabinets.", "The drawing lies flat ___ the table.", "on", "into", "Guide a new student to an object without pointing."),
("Simple Present Tense", "Describe a routine with the base verb. Add s or es for a singular third-person subject.", "Our coordinator assigns roles every Monday.", "My lab partner ___ the checklist daily.", "updates", "is update", "Describe the first three steps of your usual workday."),
("Present Continuous Tense", "Pair am, is or are with an -ing verb for work in progress at the time you describe.", "We are reviewing the layout now.", "Right now the interns ___ the report.", "are editing", "have edit", "Give a live update on two things happening around you."),
("Present Perfect Tense", "Use have or has plus a past participle when a completed action matters to the current situation.", "I have sent the revised drawing, so you can review it.", "The team ___ the new schedule, so everyone has a copy.", "has shared", "is share", "Tell a supervisor what is ready for review."),
("Present Perfect Continuous Tense", "Describe ongoing effort from a past starting point with have or has been and an -ing verb.", "We have been timing the cycle since lunch.", "Since Monday, I ___ the morning briefing.", "have been leading", "am lead", "Tell a teammate what you have been practising and for how long."),
("Simple Past Tense", "Use a past verb for an action finished at a definite past time.", "Yesterday we moved the trial to a quieter room.", "Last week our group ___ a new rota.", "wrote", "writes", "Describe one decision you made during your last project."),
("Past Continuous Tense", "Use was or were with an -ing verb to describe what was underway when another event happened.", "I was checking the drawing when the call came.", "At the moment the bell rang, we ___ notes.", "were comparing", "have compared", "Describe what you were doing when someone asked for help."),
("Past Perfect Tense", "Use had plus the past participle to make the earlier of two past actions clear.", "By the time I joined, the review had ended.", "Before the delivery arrived, we ___ a shelf.", "had cleared", "will clear", "Explain what had already happened before your demo began."),
("Past Perfect Continuous Tense", "Use had been and an -ing verb to show how long an activity continued before a past event.", "I had been observing for an hour when my shift ended.", "Before the mentor arrived, we ___ for ten minutes.", "had been rehearsing", "will rehearse", "Describe a period of preparation before a milestone."),
("Simple Future Tense", "Use will plus the base verb to make a commitment or prediction.", "I will confirm the room after lunch.", "I ___ the updated file this evening.", "will send", "will sent", "Offer to take ownership of one follow-up action."),
("Future Continuous Tense", "Use will be and an -ing verb for an activity underway at a future time.", "At noon tomorrow we will be presenting.", "During your visit I ___ the front desk.", "will be staffing", "will staffing", "Tell a visitor what your team will be doing at ten tomorrow."),
("Future Perfect Tense", "Use will have plus a past participle for work you expect to finish before a future deadline.", "By Thursday we will have printed all the labels.", "By the review, she ___ the survey.", "will have finished", "will finishing", "Name a deliverable and say when it will be ready."),
("Future Perfect Continuous Tense", "Measure the length of an ongoing activity up to a future point with will have been and an -ing verb.", "In June I will have been volunteering here for a year.", "By lunch we ___ visitors for three hours.", "will have been guiding", "will have guide", "Describe the duration of a placement as of a future date."),
("WH Questions", "Choose the missing information first. Who asks for a person, when for a time, and which for a choice.", "Which version should I send to the client?", "You need a deadline. Ask: ___ is the report due?", "When", "Who", "Ask for the owner, deadline and location of a project review."),
("Modal Verb", "Use a modal before the base verb. Could makes a polite request, while must expresses a requirement.", "Could you repeat the last measurement?", "Visitors must ___ their badges.", "wear", "wearing", "Make a polite request, then state one workshop rule."),
("Active Passive Voice", "Put the actor first to show responsibility. Put the item first with be and a past participle when reporting its status.", "Maya inspected the pump. The pump was inspected yesterday.", "The final drawings ___ by the design team yesterday.", "were approved", "were approve", "Describe one task twice, first naming the person and then the result."),
("Word Forms", "Choose the form that fits the job in the sentence. A noun can name an outcome while an adjective describes it.", "The repair was successful. Its success surprised us.", "We need your ___ before printing.", "approval", "approve", "Use improve and improvement in a two-sentence update."),
("Idioms & Phrases", "Use familiar workplace phrases when their meaning is clear to everyone. Restate them plainly when speaking across teams.", "Let's keep everyone in the loop about the move.", "What are you asking colleagues to do when you say keep me in the loop?", "Share updates with me", "Repeat the whole task", "Ask a colleague for updates in plain English and then with a familiar phrase.")
]

hr = [
"How did you choose the kind of work you want to do?",
"What part of your last semester best shows how you learn?",
"Tell me about a time you asked for help early.",
"How did you handle a disagreement over a team decision?",
"What feedback changed the way you work?",
"How would your project partner describe your contribution?",
"What did you do when two deadlines competed?",
"Describe a commitment you missed and your next action.",
"How did you include a quieter teammate?",
"What would you want to learn in your first month here?",
"How do you explain unfamiliar work to a new colleague?",
"Tell me about a decision you made with incomplete information.",
"What did you change after a project went off schedule?",
"How do you decide when to raise a concern?",
"Describe an occasion when you revised your opinion.",
"What does a reliable handover look like to you?",
"How did you adapt when your original role changed?",
"What work environment helps you do your best work?",
"What would you do if instructions from two leads conflicted?",
"How do you respond when someone challenges your estimate?",
"Describe a small improvement you initiated.",
"What responsibility would you like to grow into?",
"How do you establish trust with an unfamiliar team?",
"What did an unsuccessful attempt teach you?",
"What would you ask us to understand this role better?"
]
# Interview units use conversational prompts, followed by a second turn.
interview = [
("Introduce yourself", "Connect your year and branch to one example of work and the role you seek.", ["Introduce yourself to a campus recruiter in four sentences.", "Which experience makes that role a good fit?"]),
("Explain a project", "Begin with the user's problem, identify your own decision and finish with an observable result.", ["Explain a project to a manager outside your branch.", "What did you personally change and how did you know it helped?"]),
*[(f"HR practice {i:02d}", "Use a real example. Give the listener context, your action and what happened next.", [q, "Which detail from your experience best supports that answer?"]) for i,q in enumerate(hr,1)],
("Mock interview · Software / IT", "Speak as if a team lead is listening. Explain your decisions in everyday language.", ["Introduce yourself for a graduate software role.", "Your group demo moved to Friday. How would you update a stakeholder?", "The stakeholder asks what might slip. What would you clarify before promising a date?", "What next step would you agree on before ending the call?"]),
("Mock interview · Core engineering", "Imagine a shift supervisor interviewing you. Focus on clear ownership, timing and confirmation.", ["Introduce yourself for a graduate site or plant role.", "A handover note is missing a measurement. What would you ask the outgoing trainee?", "The trainee is unsure. How would you explain the uncertainty to your supervisor?", "How would you confirm that the next shift received the updated information?"])
]
