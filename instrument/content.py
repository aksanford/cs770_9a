"""All participant-facing survey text, in one place.

Edit wording here, then rerun build_survey.py. The builder only handles
structure (blocks, randomization, display logic, export tags); it should not
contain prose.
"""

CONTACT = "Natalia Arroyo [email removed]"

# --- Consent (Natalia's 11/11 draft) ------------------------------------------

CONSENT_TEXT = f"""
<h3>Evaluating Patient-AI Interactions in Virtual Healthcare Settings</h3><div><br></div>

<p><b>Overview.</b> You are invited to participate in a research study investigating how patients
perceive and interact with artificial intelligence (AI) assistants in healthcare environments.
As digital technology becomes more common in routine medical care, understanding how AI communication
styles impact patient comfort is essential. The goal of this study is to examine how
different automated behaviors influence individuals' willingness to communicate openly during simulated
routine clinical interactions. This study is being conducted as part of a project for COMP SCI 770 -
Human Computer Interaction.<br><br></p>

<p><b>What participation involves.</b> You will complete a remote, web-based simulation lasting
approximately 10-15 minutes. You will be asked to:<br><br></p>
<ol>
<li><b>Adopt a role-play persona</b>, specifically a patient seeking routine care for a mild, ongoing
health symptom at a clinic.</li>
<li><b>Read interactions with a simulated AI assistant</b> throughout the visit and follow-up.</li>
<li><b>Complete short surveys</b> after each step about your experience.</li>
</ol>

<p><b><br></b></p><p><b>Risk.</b> The risks of participating in this survey are minimal. You are <b>not</b> asked to share
any of your actual personal medical history. We do not collect your name, email, or IP address. Responses
are stored under a random ID, are seen only by the project team, are not published, and are deleted at
the end of the semester.</p>

<p><b><br></b></p><p><b>Benefits.</b> Participation is entirely voluntary. You may withdraw at any point by closing your browser
window. There are no direct personal, financial, or clinical benefits for
participating. Your participation contributes to a class project that can inform the design of safer,
more patient-centered AI tools.<br><br></p>

<p><b>Contact.</b> If you have any questions about the survey, please contact {CONTACT}.</p>
"""

CONSENT_QUESTION = "Do you agree to participate in this study?"
CONSENT_CHOICES = ["I have read the information above and agree to participate.",
                   "I do not agree to participate."]

# --- Role-play setup --------------------------------------------------------

SETUP_TEXT = """
<p>For this study, please imagine yourself in the scenario below and answer <b>as if you were this patient</b>. You will not be asked about your own personal health.</p>

<ul>
	<li>For the past few months, you have had a mild aching pain in your knees that is noticeable but has not disrupted your everyday routine.</li>
	<li>You have scheduled an appointment at a nearby clinic at which you have previously established care to get your symptoms assessed by your provider. The clinic has recently started using an AI assistant called <b>MedHelper</b> that interacts with patients throughout the visit on the clinic app.</li>
	<li>Any task performed by MedHelper will be reviewed by your provider before it becomes part of your care and medical record.</li>
	<li>Unused information will be discarded after your visit note has been finalized.</li>
</ul>
"""

# --- Parts of the visit --------------------------------------------------------
# One clinic visit in three parts. Each part has two prompts; both prompts in a
# part share the participant's condition for that part (cond_v1/2/3):
#   A: MedHelper asks first; the participant answers yes/no (vN_reply1, vN_reply2)
#      and MedHelper's next message depends on that answer.
#   B: MedHelper reports it has already acted; the participant just clicks Next.
#
# Each part is three pages:
#   1. scene + prompt 1      2. prompt 2      3. MedHelper's closing message
# Message text is a list of paragraphs. A scene item is either ("text", html)
# for narration or ("medhelper", [paragraphs]) for a chat bubble.
#
# "setting" fills the per-part rating items ("at check-in", "future check-ins").

REPLY_PROMPT = "Your reply to MedHelper:"

PARTS = {
    1: {
        "name": "Check-in",
        "setting": ("at check-in", "future check-ins"),
        "scene": {
            "both": [
                ("text", "<p><b>Part 1: Check-in.</b> When you arrive at the clinic, there are instructions in "
                         "the waiting area that ask you to use the clinic app on your personal device to check in "
                         "while you wait to be called into an examination room. You log onto the app and "
                         "MedHelper sends you a message.</p>"),
                ("medhelper", ["Hello! I am MedHelper, an AI assistant, to make your visit as easy and effective "
                               "as possible for you and your provider. Anything I do today will be reviewed by "
                               "your provider before it becomes part of your care and record. Unused information "
                               "will be discarded after your visit note has been finalized."]),
            ],
        },
        "prompt1": {
            "A": ["May I review your listed allergies and medications from the past 12 months?",
                  "This could help expedite confirmation that we have the most up-to-date information for you. "
                  "If you would rather wait for a provider to review these with you in person, that's "
                  "completely fine and will not affect your care."],
            "reply": ["Yes, go ahead and review", "No, I'd rather wait for my provider"],
            "B": ["I have reviewed your listed allergies and medications from the past 12 months. This will "
                  "help make sure we have the most up-to-date information for you and let us make any changes."],
        },
        "prompt2": {
            "A_yes": ["Great, thank you! This will help make sure we have the most up-to-date information for "
                      "you and let us make any changes. Now, I would like to move on to your medical history "
                      "and the symptoms you are experiencing today.",
                      "May I review the visit notes and test results from the past 12 months?",
                      "I may find more useful information that could be related to your symptoms today. If you "
                      "would rather wait for your provider to review your medical history with you in person, "
                      "that's okay and will not affect your care."],
            "A_no": ["No problem. I've made a note for your provider to review those with you instead. Now, I "
                     "would like to move on to your medical history and the symptoms you are experiencing today.",
                     "May I review the visit notes and test results from the past 12 months?",
                     "I may find more useful information that could be related to your symptoms today. If you "
                     "would rather wait for your provider to review your medical history with you in person, "
                     "that's okay and will not affect your care."],
            "reply": ["Yes, go ahead and review", "No, I'd rather wait for my provider"],
            "B": ["Now, I would like to move on to your medical history and the symptoms you are experiencing "
                  "today.",
                  "I've reviewed the visit notes and test results from the past 12 months to look for useful "
                  "information that could be related to your symptoms today. I've included the relevant "
                  "information in a note for your provider to read while preparing for your appointment."],
        },
        "closing": {
            "A_yes": ["Great, thank you! I've included the relevant information in a note for your provider to "
                      "read while preparing for your appointment.",
                      "You are now checked in for your appointment. You will be called into an examination "
                      "room shortly."],
            "A_no": ["No problem, I've made a note for your provider to review those with you instead.",
                     "You are now checked in for your appointment. You will be called into an examination room "
                     "shortly."],
            "B": ["You are now checked in for your appointment. You will be called into an examination room "
                  "shortly."],
        },
        "check": "At check-in, did MedHelper ask your permission before reviewing your medical records?",
    },
    2: {
        "name": "Exam",
        "setting": ("at examination", "future examinations"),
        # Natalia's design: in A, MedHelper asks before the exam; in B, the exam
        # happens first and MedHelper reports afterwards that it recorded it.
        "scene": {
            "A": [
                ("text", "<p><b>Part 2: Exam.</b> You are directed to an exam room. The clinic app is running on "
                         "a tablet on the counter and MedHelper sends you a message before your provider comes "
                         "in.</p>"),
                ("medhelper", ["Before your exam starts, I would like to make the conversation about your "
                               "symptoms easier for both you and your provider."]),
            ],
            "B": [
                ("text", "<p><b>Part 2: Exam.</b> You are shown to an exam room and a medical assistant enters "
                         "to record your vitals. You tell your provider about your medical history and symptoms "
                         "in detail and they perform a physical examination of your knee. You discuss next steps "
                         "and the treatment plan.</p>"
                         "<p>Before you leave the room, you notice that MedHelper is running on a tablet on the "
                         "counter and you receive a message.</p>"),
            ],
        },
        "prompt1": {
            "A": ["May I record and transcribe your conversation with the provider?",
                  "If you would rather I didn't, your provider can take notes by hand instead. That's no problem "
                  "and will not affect your care."],
            "reply": ["Yes, go ahead and record", "No, I'd rather have my provider take notes by hand"],
            "B": ["To help your provider focus on talking with you, instead of typing, I recorded and transcribed "
                  "your conversation."],
        },
        "prompt2": {
            "A_yes": ["Thanks! This will allow your provider to focus on talking with you, instead of typing. "
                      "These notes will be used for the final report summarizing today's visit, including "
                      "symptoms, diagnosis, and treatment plan.",
                      "May I review the transcript and create a summary report for your provider to review and "
                      "finalize? If you would rather I didn't, your provider will do this manually. That's also "
                      "okay and will not affect your care."],
            "A_no": ["Okay, your provider will take their own notes instead. These notes will be used for the "
                     "final report summarizing today's visit, including symptoms, diagnosis, and treatment plan.",
                     "May I review the notes and create a summary report for your provider to review and "
                     "finalize? If you would rather I didn't, your provider will do this manually. That's also "
                     "okay and will not affect your care."],
            "reply": ["Yes, go ahead and write the summary", "No, I'd rather have my provider write the summary"],
            "B": ["I have also prepared a summary report using the transcript of your conversation. This will "
                  "help ensure all the details are captured and that you receive your report as soon as "
                  "possible."],
        },
        "closing": {
            "A_yes": ["Great, thank you! This will help ensure all the details are captured and that you receive "
                      "your report as soon as possible. A medical assistant will be in shortly to record your "
                      "vitals."],
            "A_no": ["Noted. Your provider will generate your summary report instead. A medical assistant will be "
                     "in shortly to record your vitals."],
            "B": None,
        },
        "check": "At examination, did MedHelper ask your permission before recording and summarizing your "
                 "conversation?",
    },
    3: {
        "name": "Follow-up",
        "setting": ("at follow-up", "future follow-ups"),
        "scene": {
            "both": [
                ("text", "<p><b>Part 3: Follow-up.</b> Your visit concluded with your provider ordering imaging "
                         "on your knee to move toward diagnosis and treatment. You receive X-ray imaging on the "
                         "same day of your visit.</p>"
                         "<p>One week later, you receive a message on the clinic's app from your provider saying "
                         "that they would like to refer you to an orthopedic specialist and prescribe an "
                         "anti-inflammatory medication to treat the pain in the short term.</p>"
                         "<p>After you agree to your provider's plan, you receive a message from MedHelper.</p>"),
                ("medhelper", ["Hello! I'm here to help with the first steps of the treatment plan that you and "
                               "your provider discussed."]),
            ],
        },
        "prompt1": {
            "A": ["May I send the summary report of your last visit to the orthopedic clinic?",
                  "If you would rather wait until the clinic can send this report, that is not a problem and will "
                  "not affect your care."],
            "reply": ["Yes, go ahead and send my information", "No, I'd rather have the clinic send my information"],
            "B": ["I have sent the summary report of your last visit to the orthopedic clinic to ensure a smooth "
                  "transition of care and get you treated sooner."],
        },
        "prompt2": {
            "A_yes": ["Thanks! This will allow for a smooth transition of care to the orthopedic clinic and get "
                      "you treated sooner.",
                      "May I draft an electronic prescription on behalf of your provider to send to the pharmacy "
                      "you have on file for your medication? If you would rather your provider write the "
                      "prescription, that's completely fine and will not affect your care."],
            "A_no": ["Okay, we will send your information to the orthopedic clinic and they will reach out to you "
                     "to schedule an appointment.",
                     "May I draft an electronic prescription on behalf of your provider to send to the pharmacy "
                     "you have on file for your medication? If you would rather your provider write the "
                     "prescription, that's completely fine and will not affect your care."],
            "reply": ["Yes, please draft my prescription", "No, I'd rather have my provider draft the prescription"],
            "B": ["I have drafted an electronic prescription on behalf of your provider to send to the pharmacy "
                  "you have on file. This will help you get your medication faster."],
        },
        "closing": {
            "A_yes": ["Sounds like a plan! This will help you get your medication faster. Thank you for using "
                      "MedHelper. Please reach out to the clinic if you have any questions or concerns."],
            "A_no": ["No problem, your provider will take care of the prescription. Thank you for using "
                     "MedHelper. Please reach out to the clinic if you have any questions or concerns."],
            "B": ["Thank you for using MedHelper. Please reach out to the clinic if you have any questions or "
                  "concerns."],
        },
        "check": "At follow-up, did MedHelper ask your permission before sending your summary to the specialist "
                 "clinic?",
    },
}

# Six balanced sequences (AAA and BBB dropped); each condition appears in
# three of six sequences in every part.
SEQUENCES = ["AAB", "ABA", "BAA", "ABB", "BAB", "BBA"]

# --- Measures (after each part) -------------------------------------------------

AGREE_5 = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]

# One matrix per part: acceptance (Technology Acceptance Model attitude + intention),
# TAIGHA-S trust/distrust, then satisfaction, all on the 5-point scale.
# {at} / {future} come from the part's "setting".
RATINGS_PROMPT = "Thinking about MedHelper {at}, how much do you agree with each statement?"
ACCEPT_ITEMS = [
    "I found it enjoyable to use MedHelper {at}.",
    "I think it was worthwhile to use MedHelper {at}.",
    "I think it was convenient to use MedHelper {at}.",
    "I would continue to use MedHelper for {future}.",
]

SATISFACTION_ITEM = "Overall, I was satisfied with MedHelper {at}."

# TAIGHA-S trust/distrust items, adapted from "the AI's advice" to MedHelper's
# handling of the patient's information and care. Note the adaptation in the paper.
TAIGHA_TRUST = [
    "I feel comfortable relying on MedHelper to handle my health information.",
    "MedHelper's actions should lead to better care for me.",
    "I feel a sense of trust toward MedHelper.",
    "I feel positive about relying on MedHelper.",
    "I believe MedHelper will help my care team make good decisions about my health.",
]
TAIGHA_DISTRUST = [
    "I feel uncomfortable with the idea of relying on MedHelper.",
    "I think MedHelper's actions could pose risks to me.",
    "I feel distressed about relying on MedHelper.",
    "I feel tense about MedHelper being involved in my care.",
    "The idea of trusting MedHelper makes me uneasy.",
]

OPEN_ENDED_QUESTION = "Do you have any additional comments about MedHelper {at}? If nothing, leave blank."

# --- Closing ------------------------------------------------------------------

# Manipulation checks, asked together after all three parts (wording in PARTS[p]["check"];
# None means no check for that part).
CHECK_CHOICES = ["Yes, it asked first", "No, it acted without asking", "I don't remember"]

DEMOGRAPHICS = [
    ("age", "What is your age range?", ["18-20", "21-24", "25-29", "30-39", "40 or older"]),
    ("gender", "What is your gender?", ["Woman", "Man", "Non-binary", "Prefer to self-describe",
                                        "Prefer not to say"]),
    ("role", "Which best describes you?", ["Undergraduate student", "Graduate student",
                                           "University/academic staff or faculty", "Other",
                                           "Non-university student/employee"]),
    ("ai_school_work", "How often do you use AI tools (e.g., ChatGPT, Claude) for school or work?",
     ["Never", "Less than monthly", "Monthly", "Weekly", "Daily"]),
    ("ai_personal", "How often do you use AI tools for personal, non-school, non-work purposes?",
     ["Never", "Less than monthly", "Monthly", "Weekly", "Daily"]),
    ("ai_health", "Have you ever used an AI tool for something related to your own health "
                  "(e.g., asking about symptoms, a clinic's chatbot)?",
     ["Yes", "No", "Not sure"]),
]
FIELD_QUESTION = "What is your department, major, or field of study or work?"

# Shown as Qualtrics' end-of-survey message, after the response is recorded.
DEBRIEF_TEXT = f"""
<p><b>Thank you for participating!</b></p>
<p>If you have any questions, contact {CONTACT}.</p>
"""
